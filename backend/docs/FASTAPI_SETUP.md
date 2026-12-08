# Menjalankan adapter HTTP TuturIn v4.0

Dari direktori Python yang berisi main.py dan requirements.txt, gunakan virtual environment proyek. Pastikan konfigurasi AuraDB dan Ollama yang digunakan CLI tersedia bagi proses Uvicorn.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn api.app:app --host 127.0.0.1 --port 8000 --workers 1
```

OpenAPI tersedia di http://127.0.0.1:8000/docs. Adapter pengembangan ini menggunakan satu proses. Import modul menyiapkan route. Lifespan menyiapkan runtime dan store; panggilan ready atau turn pertama merakit pipeline lewat factory lengkap main.py, termasuk RAG, dan memasang PairwiseCandidateVerifier. Satu driver dipakai per proses dan setiap operasi memakai session sendiri. Shutdown menutup driver setelah probe yang sedang berjalan selesai.

## Redis dan kredensial internal

Untuk Redis lokal dengan Docker, buat container sekali. Volume menyimpan data Redis saat container dimulai kembali.

```powershell
docker run --name tuturin-redis -d -p 127.0.0.1:6379:6379 -v tuturin-redis-data:/data redis:7-alpine redis-server --appendonly yes
docker exec tuturin-redis redis-cli PING
```

Jalankan Redis sebelum menguji readiness. Untuk container yang sudah dibuat gunakan `docker start tuturin-redis`. Tetapkan `REDIS_URL=redis://127.0.0.1:6379/0`, `REDIS_CONTEXT_TTL_SECONDS=86400` dan `TUTURIN_SERVICE_TOKEN` di environment proses atau file .env lokal. Gunakan secret acak yang sama pada kedua backend. Nilai environment proses mendapat prioritas. Di deployment gunakan jaringan privat, kontrol akses Redis dan koneksi TLS melalui `rediss://`. Simpan secret di pengelola secret. Batasi akses HTTP ke backend Laravel dan lindungi lalu lintas antar-service dengan TLS.

## Memeriksa layanan

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health/live
Invoke-RestMethod http://127.0.0.1:8000/health/ready
```

Live mengembalikan HTTP 200 dengan `{"status":"live"}` tanpa membuat pipeline atau menyentuh dependensi. Ready mengembalikan 200 dengan `{"status":"ready"}` bila token server terkonfigurasi, Redis menjawab PING, query baca `RETURN 1` pada database konfigurasi berhasil, Ollama melaporkan model yang dikonfigurasi tersedia melalui daftar model, dan korpus berisi entri. Timeout tunggu default adalah 3 detik untuk probe pipeline setelah pemeriksaan Redis. Saat baru mulai, initialize_ollama juga memeriksa model. Pemeriksaan yang lambat dapat menyebabkan 503; ulangi setelah beberapa saat. Hanya satu pemeriksaan aktif. I/O yang sudah berjalan di thread dapat bertahan hingga timeout driver/klien, termasuk ketika proses sedang berhenti. Tidak ada generasi Qwen pada probe.

Contoh 503: `{"detail":{"code":"NOT_READY","dependency":"ollama"}}`. Nama dependensi publik lain adalah neo4j, knowledge, pipeline, redis dan authentication. Konfigurasi koneksi dan pesan exception tidak dikirimkan ke client.

## Mengirim turn

```powershell
$turn = @{
  conversation_id = 'demo'
  turn_id = '00000000-0000-4000-8000-000000000001'
  expected_version = 0
  question = 'reset'
} | ConvertTo-Json
# Contoh untuk dua backend lokal dengan token uji yang sama
$headers = @{ Authorization = 'Bearer contoh-token-lokal'; 'X-TuturIn-User-ID' = 'demo-user-A' }
Invoke-RestMethod -Headers $headers -Method Post -Uri http://127.0.0.1:8000/v1/conversations/demo/turns -ContentType 'application/json' -Body $turn
```

Respons berikut direkam melalui TestClient dengan ConversationPipeline dan dependency fixture.

```json
{
  "conversation_id": "demo",
  "turn_id": "00000000-0000-4000-8000-000000000001",
  "version": 1,
  "result": {
    "success": true, "status": "CONTEXT_RESET", "question": "reset",
    "message": "Konteks percakapan telah direset.", "answer": "Konteks percakapan telah direset.",
    "metadata": {
      "pipeline": "TuturIn Conversation Pipeline", "pipeline_version": "4.0.0",
      "started_at": "2026-12-01T07:24:00.331115+00:00",
      "completed_at": "2026-12-01T07:24:00.331129+00:00"
    }
  }
}
```

Untuk turn berikutnya gunakan conversation_id yang sama, UUID turn baru, dan expected_version sesuai version terakhir. Reset mengosongkan context dan tetap menaikkan versi. Contoh hubungan, RAG, klarifikasi, evidence serta reverse lookup tersedia di [kontrak Tahap 1](API_CONTRACT.md). Adapter menjalankan run(question, user_context) di handler sinkron lalu project_turn dan to_json sebelum commit.

| HTTP | Makna untuk client |
|---|---|
| 200 | Turn ditangani. Baca result.status, inference.status, atau overall_status. INCOMPLETE, AMBIGUOUS, PARTIAL, dan RESULT_LIMIT_EXCEEDED tetap mempertahankan arti masing-masing. Pencapaian batas retrieval masih membawa kegagalan inferensi di envelope. |
| 401 | Bearer token hilang atau salah. |
| 422 | DTO tidak valid atau ID di URL berbeda dari body. |
| 409 | VERSION_CONFLICT. Versi yang diminta berbeda dari versi store. |
| 503 | Dependensi wajib belum siap. Jika dependency gagal setelah pipeline mengembalikan error, detail juga memuat status domain ketika tersedia. |
| 500 | Pipeline melaporkan error saat dependensi siap, terjadi exception tak terduga, atau state gagal diserialisasi. Untuk error pipeline terstruktur lihat detail.status, inference_status, retrieval_status bila tersedia. |

Laravel harus menyusun kedua header dari konfigurasi server dan identitas pengguna yang telah diautentikasi. Abaikan header identitas dari browser. Owner ID menerima 1–128 karakter ASCII berupa huruf, angka, garis bawah, titik, dan tanda hubung. Titik hanya diizinkan setelah karakter pertama.

Setiap ID percakapan berlaku global. Key `tuturin:context:<conversation_id>` menyimpan satu objek JSON dengan `owner`, `version`, dan seluruh `context`, termasuk `_tuturin_entity_pending` di root. Pemilik terikat pada commit pertama yang sukses. Satu operasi SET memperbarui record sekaligus TTL dalam detik. Pembacaan, kesalahan, dan konflik versi tidak memperpanjang TTL. Setelah kedaluwarsa, request versi lama mendapat 409. Versi 0 dapat memulai percakapan baru. Laravel sebaiknya membuat ID percakapan unik dan opak. Restart FastAPI dapat melanjutkan record selama Redis masih menyimpannya. Persistensi setelah restart Redis sendiri bergantung pada konfigurasi penyimpanan Redis.

Untuk memeriksa ownership, kirim turn pertama dengan demo-user-A lalu ulangi memakai demo-user-B pada URL yang sama. Hasilnya 409 dengan kode VERSION_CONFLICT, tanpa detail pemilik. Kembalikan header demo-user-A dan gunakan expected_version=1 untuk turn kedua. Untuk memeriksa pemulihan, restart FastAPI di antara kedua turn. Untuk simulasi gangguan pada container lokal uji, hentikan Redis dan periksa bahwa live memberi 200, sedangkan ready dan turn terautentikasi memberi 503. Hidupkan kembali container untuk melanjutkan.

## Lease, commit, dan pemulihan

Gunakan Redis standalone versi 7 atau lebih baru dengan satu primary dan kebijakan penyimpanan yang sesuai. Jalankan FastAPI dengan satu worker. Setiap conversation_id memiliki key lease tersendiri. Redis memberikan lease kepada satu request melalui WATCH dan transaksi pendek. Heartbeat memeriksa token unik dan memperpanjang TTL setiap sepertiga durasi lease. Default REDIS_TURN_LEASE_SECONDS adalah 60. Selama inferensi, pipeline bekerja pada salinan konteks di memori. Sebelum commit, heartbeat berhenti dan store memeriksa kembali token, snapshot konteks termasuk versi, serta key respons. Dalam satu MULTI/EXEC store menulis konteks dan respons serta menghapus lease. Kehilangan lease atau kegagalan heartbeat membatalkan commit.

Key tuturin:reply:<hash> menyimpan hash payload, status HTTP, body respons dan checksum. Hash key berasal dari array JSON pemilik, percakapan dan UUID turn. Default REDIS_IDEMPOTENCY_TTL_SECONDS adalah 86400. TTL efektif adalah minimum konfigurasi tersebut dan TTL konteks. Replay dan konflik tidak memperpanjang TTL. Setelah record replay kedaluwarsa, request kembali mengikuti pemeriksaan versi. Jika konteks juga kedaluwarsa, versi 0 dapat memulai percakapan baru. Gunakan ID percakapan unik dan batasi jendela retry Laravel.

Jika proses berhenti sebelum EXEC, lease kedaluwarsa dan retry dapat menjalankan ulang inferensi. Jika proses berhenti setelah commit, retry membaca respons asli. Redis yang kehilangan state karena eviction, penghapusan, atau pemulihan backup juga dapat kehilangan jaminan replay. Atur kapasitas, persistensi dan kebijakan noeviction sesuai kebutuhan deployment. Lihat [kontrak retry Laravel](API_CONTRACT.md#retry-turn-http-tahap-3b).

## Pengujian

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-test-api.txt
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider tests/test_redis_context_store.py tests/test_api_authentication.py tests/test_conversation_ownership.py tests/test_http_api.py tests/test_context_store.py tests/test_api_schemas.py
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider
```

TestClient mengirim request ASGI in-process. Tes memakai fakeredis, fixture dan mock untuk layanan luar. Di Windows event loop TestClient tetap memerlukan izin membuat socketpair lokal.

Untuk tes integrasi opsional, tetapkan TUTURIN_TEST_REDIS_URL ke database Redis khusus pengujian lalu jalankan:

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/live_redis_turn.py
```

Tes tersebut menulis record ber-ID acak dengan TTL 30 detik dan memeriksa replay dari client kedua. Suite aktif menggunakan fakeredis.

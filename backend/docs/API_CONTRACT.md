# Kontrak turn TuturIn v4.0 · versi 1

Kontrak Python ini menyiapkan pertukaran JSON dengan Laravel. Pemanggil memvalidasi request, memuat konteks yang sesuai, memanggil `ConversationPipeline.run(request.question, context)`, lalu memberikan hasil asli dan nomor versi hasil commit kepada `api.schemas.project_turn`. Adapter HTTP memeriksa kepemilikan dan versi melalui Redis. Hasil proyeksi dikirim setelah commit.

```python
from api.schemas import TurnRequest, project_turn

request = TurnRequest.model_validate_json(body)
raw = pipeline.run(request.question, context)
reply_json = project_turn(request, result=raw, version=committed_version).to_json()
```

## Aturan transport

- conversation_id adalah string identitas percakapan berisi teks. turn_id berbentuk UUID dalam JSON. expected_version adalah integer minimal 0, version pada respons minimal 1. question dibersihkan dari spasi tepi dan panjangnya 1–4000 karakter. Field tambahan request ditolak. JSON Schema dapat diperoleh dari TurnRequest.model_json_schema() dan TurnResponse.model_json_schema().
- Envelope selalu memuat conversation_id, turn_id, version dan result. Result memuat success, status, question, message, metadata dan answer. Jika jawaban kosong atau absen, isi answer berasal dari message publik. Kegagalan dependency dapat membawa URI atau exception di message; adapter mengganti teks kegagalan yang belum dikenal dengan keterangan umum serta menyimpan kode/stage terstruktur. Jawaban pengguna, istilah terpilih dan inferensi sukses berasal dari pipeline.
- Absen dan null dibedakan oleh to_json(). Tidak ada konversi umum ke string. Hanya UUID transport yang dikonversi eksplisit. Nilai non-finite, objek Python khusus dalam field publik serta pasangan yang saling bertentangan ditolak. Objek internal di luar proyeksi tidak ikut diserialisasi.
- api/projection.py memakai daftar field yang diizinkan per struktur. Referensi rule, fact, source fact, path dan proof dipertahankan per witness. Endpoint dapat diwarisi dari pasangan terverifikasi di hasil, dari entri reverse terkait, atau dari konteks explanation. Witness dewasa di dalam proof anak sepupu memiliki target dan path sendiri. ID sumber dapat diambil dari fakta retrieval yang sama. Jika identitas tidak tersedia, field tetap absen. Metadata properti node, trace tahap mentah, prompt, credentials dan dokumen yang tidak disitasi tidak dipublikasikan.
- Pertahankan urutan array respons. Nomor pilihan reverse mengikuti daftar verified_candidates dan teks dari pipeline. Pada turn lanjutan daftar dapat absen. Untuk sitasi, gunakan knowledge.sources dengan knowledge.used_knowledge_ids. knowledge.count tetap merekam jumlah hasil pencarian; knowledge.results publik hanya berisi dokumen yang dipakai.

## Peta cabang aktif

| Keluaran pipeline | Lokasi keputusan dan isi publik |
|---|---|
| MATCH_FOUND, INCOMPLETE, AMBIGUOUS, NO_MATCH, RULES_NOT_ELIGIBLE, PROVISIONAL_MATCH | ConversationPipeline._execute_relationship_pipeline memberi status luar COMPLETED untuk hasil inferensi yang berhasil diproses. Baca inference.status, inference.result.selected_term_id/name, candidates, alternative_terms, incomplete/unresolved/ineligible/conflicts dan evidence_items sesuai ketersediaan. |
| NO_GRAPH_FACTS, UNVERIFIED_KINSHIP | Cabang khusus _execute_relationship_pipeline dapat menempatkan status di luar dan di dalam inference. result.provisional dapat memuat basis, scope dan required_clarification tanpa term terpilih. |
| GENERAL_QUERY, KNOWLEDGE_INSUFFICIENT, KNOWLEDGE_RESPONSE_ERROR | _run_general_knowledge membedakan jawaban terverifikasi, data kurang dan kegagalan validasi. Baca knowledge, response dan system_provenance. Daftar sumber terpakai dapat kosong. |
| REVERSE_LOOKUP termasuk PARTIAL | _reverse_request mempertahankan overall_status, discovery_complete, verification_complete, hitungan, alasan dan enam kategori kandidat. _reverse_followup dapat mengembalikan previous_result dan explanation tanpa daftar awal. |
| NEEDS_CLARIFICATION, ENTITY_AMBIGUOUS | _build_clarification_result, _build_pending_prompt dan cabang reverse memberi reason/missing atau role/options bergantung kasus. Kirim pilihan sebagai pertanyaan berikut. |
| PREVIOUS_RESULT_EXPLAINED | _turn dan _previous_explanation memberi previous_status, previous_question, previous_references serta explanation. Untuk penjelasan langsung periksa juga explanation pada COMPLETED. |
| RESULT_LIMIT_EXCEEDED, INFERENCE_ERROR | _run_inference mempertahankan kegagalan. inference.status dapat PIPELINE_FAILED, inference.retrieval_status dan error.type/stage menerangkan penyebabnya. Objek inference bisa absen bila terjadi exception sebelum engine mengembalikan hasil. |
| REVERSE_LOOKUP_FAILED, CONTEXT_RESET | _reverse_request mengembalikan reason/error dan hasil verifier jika tersedia. run menangani reset dengan status luar tanpa hasil inferensi. |

## Contoh JSON

Enam contoh di bawah adalah contoh kontrak sintetis dengan ID pendek agar mudah dibaca. Hanya bagian publik yang diperlukan untuk memperlihatkan perbedaan cabang yang dicantumkan. Request dan respons dipasangkan melalui turn_id. Dalam penggunaan sebenarnya metadata waktu, pilihan, dan bukti mengikuti hasil pipeline.

### MATCH_FOUND

Request

```json
{"conversation_id":"chat-42","turn_id":"00000000-0000-4000-8000-000000000001","expected_version":0,"question":"Apa hubungan Rini dengan Budi?"}
```

Response

```json
{
  "conversation_id": "chat-42",
  "turn_id": "00000000-0000-4000-8000-000000000001",
  "version": 1,
  "result": {
    "success": true,
    "status": "COMPLETED",
    "question": "Apa hubungan Rini dengan Budi?",
    "message": "Rini menyapa Budi sebagai Ito.",
    "answer": "Rini menyapa Budi sebagai Ito.",
    "metadata": {
      "pipeline": "TuturIn Conversation Pipeline"
    },
    "entities": {
      "ego_id": "E",
      "target_id": "T"
    },
    "inference": {
      "status": "MATCH_FOUND",
      "result": {
        "selected_term_id": "PT013",
        "selected_term_name": "Ito"
      }
    },
    "evidence_items": [
      {
        "term_id": "PT013",
        "rule_id": "PT013-R02",
        "fact_id": "F1",
        "source_fact_id": "F1",
        "path_id": "J1",
        "ego_id": "E",
        "target_id": "T"
      }
    ]
  }
}
```

### NEEDS_CLARIFICATION

Request

```json
{"conversation_id":"chat-42","turn_id":"00000000-0000-4000-8000-000000000002","expected_version":0,"question":"Dia?"}
```

Response

```json
{
  "conversation_id": "chat-42",
  "turn_id": "00000000-0000-4000-8000-000000000002",
  "version": 1,
  "result": {
    "success": true,
    "status": "NEEDS_CLARIFICATION",
    "question": "Dia?",
    "message": "Sebutkan siapa ego dan siapa target yang Anda maksud.",
    "answer": "Sebutkan siapa ego dan siapa target yang Anda maksud.",
    "metadata": {
      "pipeline": "TuturIn Conversation Pipeline"
    },
    "clarification": {
      "required": true,
      "reason": "UNRESOLVED_REFERENCE"
    }
  }
}
```

### GENERAL_QUERY

Request

```json
{"conversation_id":"chat-42","turn_id":"00000000-0000-4000-8000-000000000003","expected_version":0,"question":"Apa itu Tunggane?"}
```

Response

```json
{
  "conversation_id": "chat-42",
  "turn_id": "00000000-0000-4000-8000-000000000003",
  "version": 1,
  "result": {
    "success": true,
    "status": "GENERAL_QUERY",
    "question": "Apa itu Tunggane?",
    "message": "Tunggane adalah sapaan untuk saudara laki-laki istri.",
    "answer": "Tunggane adalah sapaan untuk saudara laki-laki istri.",
    "metadata": {
      "pipeline": "TuturIn Conversation Pipeline"
    },
    "knowledge": {
      "count": 1,
      "used_knowledge_ids": [
        "knowledge:PT034"
      ],
      "sources": [
        {
          "knowledge_id": "knowledge:PT034",
          "source_type": "knowledge_document"
        }
      ]
    },
    "response": {
      "context_sufficient": true
    }
  }
}
```

### REVERSE_LOOKUP PARTIAL

Request

```json
{"conversation_id":"chat-42","turn_id":"00000000-0000-4000-8000-000000000004","expected_version":0,"question":"Siapa saja Ito dari Rini?"}
```

Response

```json
{
  "conversation_id": "chat-42",
  "turn_id": "00000000-0000-4000-8000-000000000004",
  "version": 1,
  "result": {
    "success": true,
    "status": "REVERSE_LOOKUP",
    "question": "Siapa saja Ito dari Rini?",
    "message": "Satu kandidat terverifikasi; satu kandidat belum dapat dipastikan.",
    "answer": "Satu kandidat terverifikasi; satu kandidat belum dapat dipastikan.",
    "metadata": {
      "pipeline": "TuturIn Conversation Pipeline"
    },
    "overall_status": "PARTIAL",
    "reverse_lookup": {
      "ego_id": "E",
      "requested_term_id": "PT013",
      "overall_status": "PARTIAL",
      "reason": "INCONCLUSIVE_PAIRS",
      "discovery_complete": true,
      "verification_complete": false,
      "candidate_count": 2,
      "verified_count": 1,
      "verified_candidates": [
        {
          "target_id": "T",
          "inferred_term_id": "PT013",
          "verification_status": "VERIFIED",
          "evidence": [
            {
              "term_id": "PT013",
              "rule_id": "PT013-R02",
              "fact_id": "F1",
              "source_fact_id": "F1",
              "path_id": "J1",
              "ego_id": "E",
              "target_id": "T"
            }
          ]
        }
      ],
      "incomplete_candidates": [
        {
          "target_id": "U",
          "inference_status": "INCOMPLETE"
        }
      ],
      "term_mismatch_candidates": [],
      "ambiguous_candidates": [],
      "failed_candidates": [],
      "unresolved_candidates": []
    }
  }
}
```

### PREVIOUS_RESULT_EXPLAINED

Request

```json
{"conversation_id":"chat-42","turn_id":"00000000-0000-4000-8000-000000000005","expected_version":1,"question":"Apa bukti yang mendasari hubungan itu?"}
```

Response

```json
{
  "conversation_id": "chat-42",
  "turn_id": "00000000-0000-4000-8000-000000000005",
  "version": 2,
  "result": {
    "success": true,
    "status": "PREVIOUS_RESULT_EXPLAINED",
    "question": "Apa bukti yang mendasari hubungan itu?",
    "message": "Rini dan Budi memiliki satu orang tua bersama.",
    "answer": "Rini dan Budi memiliki satu orang tua bersama.",
    "metadata": {
      "pipeline": "TuturIn Conversation Pipeline"
    },
    "previous_status": "MATCH_FOUND",
    "previous_references": [
      {
        "rule_id": "PT013-R02",
        "fact_id": "F1",
        "path_id": "J1"
      }
    ],
    "explanation": {
      "answer": "Rini dan Budi memiliki satu orang tua bersama.",
      "source": "QWEN",
      "validation": "SUPPORTED_CLAIMS",
      "context": {
        "ego_id": "E",
        "target_id": "T",
        "term_id": "PT013",
        "witnesses": [
          {
            "term_id": "PT013",
            "rule_id": "PT013-R02",
            "fact_id": "F1",
            "source_fact_id": "F1",
            "path_id": "J1",
            "ego_id": "E",
            "target_id": "T",
            "node_ids": [
              "E",
              "P",
              "T"
            ],
            "directions": [
              "UP",
              "DOWN"
            ]
          }
        ]
      }
    }
  }
}
```

### INCOMPLETE

Request

```json
{"conversation_id":"chat-42","turn_id":"00000000-0000-4000-8000-000000000006","expected_version":0,"question":"Apa hubungan Rini dengan Maya?"}
```

Response

```json
{
  "conversation_id": "chat-42",
  "turn_id": "00000000-0000-4000-8000-000000000006",
  "version": 1,
  "result": {
    "success": true,
    "status": "COMPLETED",
    "question": "Apa hubungan Rini dengan Maya?",
    "message": "Bukti belum cukup untuk memilih istilah.",
    "answer": "Bukti belum cukup untuk memilih istilah.",
    "metadata": {
      "pipeline": "TuturIn Conversation Pipeline"
    },
    "inference": {
      "status": "INCOMPLETE",
      "result": {
        "selected_term_id": null,
        "selected_term_name": null,
        "incomplete": [
          {
            "rule_id": "PT018-R05",
            "missing_fields": [
              "relative_age"
            ]
          }
        ]
      }
    }
  }
}
```

## Retry turn HTTP (Tahap 3B)

Identitas turn adalah tuple pemilik terautentikasi, conversation_id, dan UUID turn_id. Fingerprint memakai SHA-256 atas array JSON UTF-8 ringkas yang berisi question setelah validasi DTO dan expected_version. Replay memerlukan token dan pemilik yang sah. Selama record tersedia, retry identik mengembalikan status HTTP dan body asli, termasuk metadata, evidence, dan versi saat commit. Versi pada replay dapat lebih lama daripada versi terkini. Laravel harus menjaga urutan turn saat memperbarui riwayat.

| Respons | Tindakan Laravel |
|---|---|
| Timeout jaringan atau 503 | Ulangi dengan backoff terbatas, turn_id dan seluruh payload yang sama. Commit mungkin sudah terjadi. |
| 409 TURN_IN_PROGRESS | Tunggu lalu ulangi request identik. |
| 409 IDEMPOTENCY_KEY_REUSED | Periksa permintaan asal. Pertanyaan atau expected_version yang berubah merupakan turn baru dan memerlukan UUID baru. |
| 409 VERSION_CONFLICT | Rekonsiliasi riwayat dan versi dari respons yang telah dikonfirmasi. Kirim turn baru dengan versi terbaru hanya jika pengguna masih menghendakinya. |
| 500 INVALID_CONTEXT | Periksa integritas penyimpanan. Respons tersimpan yang rusak menghentikan pemrosesan. |

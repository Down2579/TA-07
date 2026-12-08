# TuturIn (TA-07)

Repository ini menggabungkan frontend Laravel dan backend AI Python dalam satu folder proyek (`TA-07`):

- `partuturan/` — Frontend web **Laravel 12** (PHP 8.2+, SQLite, Blade).
- `backend/` — Backend API **FastAPI** (Python 3.10+, Neo4j, Ollama, Redis, Rule Engine Batak Toba).

## Persiapan Awal (Sekali Saja)

### 1. Siapkan Backend (`backend/`)
Masuk ke `backend/`, buat virtual environment Python, pasang dependensi, dan salin `.env.example` menjadi `.env`:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Isi `backend/.env` dengan kredensial Neo4j, model Ollama, URL Redis, serta `TUTURIN_SERVICE_TOKEN`.

### 2. Siapkan Frontend (`partuturan/`)
Masuk ke `partuturan/`, pastikan `.env` sudah ada, lalu samakan `TUTURIN_SERVICE_TOKEN` dengan yang ada di `backend/.env`:

```env
TUTURIN_API_URL=http://127.0.0.1:8000
TUTURIN_SERVICE_TOKEN=isi-token-yang-sama-dengan-backend
TUTURIN_API_TIMEOUT=180
```

Jalankan migrasi database SQLite (sekali saja):

```powershell
cd partuturan
php artisan migrate
```

## Menjalankan Aplikasi Secara Lokal

Pastikan **Neo4j**, **Ollama**, dan **Redis** (misalnya `docker start tuturin-redis`) sudah berjalan, lalu buka **2 terminal** dari folder `TA-07`:

1. **Terminal 1 — Backend FastAPI (port 8000)**:
   ```powershell
   cd backend
   .\.venv\Scripts\python.exe -m uvicorn api.app:app --host 127.0.0.1 --port 8000 --workers 1
   ```
   Cek kesiapan di `http://127.0.0.1:8000/health/ready`.

2. **Terminal 2 — Frontend Laravel (port 8080)**:
   ```powershell
   cd partuturan
   php artisan serve --port=8080
   ```
   Buka `http://127.0.0.1:8080/chatbot`.

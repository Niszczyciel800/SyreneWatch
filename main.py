import os
import uuid
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

app = FastAPI(title="System Magazynowania Dokumentów")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Storage paths ──────────────────────────────────────────────
UPLOAD_DIR = Path(os.environ.get("UPLOAD_DIR", "/tmp/uploads"))
DB_PATH = Path(os.environ.get("DB_PATH", "/tmp/dokumenty.db"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc", ".xlsx", ".xls", ".png", ".jpg", ".jpeg"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


# ── Database setup ─────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS metadane (
            id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            stored_path TEXT NOT NULL,
            size_bytes INTEGER NOT NULL,
            content_type TEXT,
            client_id TEXT,
            upload_time TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


init_db()


# ── Routes ─────────────────────────────────────────────────────
@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    recaptcha_token: str = Form(default=""),
    client_id: str = Form(default="anonymous"),
):
    # Validate extension
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Niedozwolony typ pliku: {ext}")

    # Read and validate size
    file_bytes = await file.read()
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="Plik za duży (max 10 MB).")

    # Save file locally
    unique_name = f"{uuid.uuid4()}{ext}"
    file_path = UPLOAD_DIR / unique_name
    file_path.write_bytes(file_bytes)

    # Save metadata to SQLite
    record_id = str(uuid.uuid4())
    upload_time = datetime.now(timezone.utc).isoformat()

    conn = get_db()
    conn.execute(
        "INSERT INTO metadane VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (record_id, file.filename, unique_name, len(file_bytes),
         file.content_type, client_id, upload_time, "success")
    )
    conn.commit()
    conn.close()

    return {
        "status": "ok",
        "message": f"Plik '{file.filename}' został zapisany.",
        "id": record_id,
    }


@app.get("/files")
async def list_files():
    """Returns all uploaded file metadata — used for the dashboard."""
    conn = get_db()
    rows = conn.execute(
        "SELECT id, filename, size_bytes, content_type, client_id, upload_time, status "
        "FROM metadane ORDER BY upload_time DESC LIMIT 100"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.get("/stats")
async def stats():
    """Simple stats endpoint."""
    conn = get_db()
    total = conn.execute("SELECT COUNT(*), SUM(size_bytes) FROM metadane").fetchone()
    by_type = conn.execute(
        "SELECT content_type, COUNT(*) as count FROM metadane GROUP BY content_type"
    ).fetchall()
    conn.close()
    return {
        "total_files": total[0],
        "total_size_bytes": total[1] or 0,
        "by_type": [dict(r) for r in by_type],
    }


@app.get("/health")
async def health():
    return {"status": "ok"}


app.mount("/", StaticFiles(directory="static"), name="static")

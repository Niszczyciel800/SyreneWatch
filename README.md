# System Magazynowania Dokumentów

> Patryk Caban, Piotr Jędrusik, Mateusz Bal, Kewin Działach, Mateusz Kania

A document storage and archiving system built as a university project at WSB University. Files are uploaded via a web interface, stored on the server, and their metadata is tracked in a SQLite database with a live analytics dashboard.

## Stack

- **Frontend**: HTML/JS — drag-and-drop upload, real-time dashboard
- **Backend**: Python FastAPI
- **Storage**: Local filesystem (SQLite for metadata)
- **Deployment**: Docker / Railway

## Features

- Upload files (PDF, DOCX, XLSX, JPG/PNG) up to 10 MB
- Drag-and-drop interface
- Metadata tracking (filename, size, client ID, timestamp)
- Live dashboard with file list and stats
- REST API (`/upload`, `/files`, `/stats`, `/health`)

## Run locally

```bash
pip install -r requirements.txt
uvicorn main:app --reload
# Open: http://localhost:8000
```

## Deploy to Railway

1. Push this repo to GitHub
2. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub repo
3. Railway auto-detects the Dockerfile and deploys
4. You get a public URL in ~2 minutes

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Web interface |
| POST | `/upload` | Upload a file |
| GET | `/files` | List all uploaded files (JSON) |
| GET | `/stats` | Aggregate stats (JSON) |
| GET | `/health` | Health check |

## Project Structure

```
├── main.py              # FastAPI backend
├── requirements.txt     # Python dependencies
├── Dockerfile           # Container config
└── static/
    └── index.html       # Frontend + dashboard
```

#!/usr/bin/env python3
from __future__ import annotations
import sys, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ── Load .env before anything else ───────────────────────────────────────────
_env_file = ROOT / ".env"
if _env_file.exists():
    for line in _env_file.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, _, v = line.partition("=")
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

if not os.environ.get("ANTHROPIC_API_KEY"):
    print("⚠  ANTHROPIC_API_KEY not set — use the Settings page in the UI to set it.")
else:
    k = os.environ["ANTHROPIC_API_KEY"]
    print(f"✓  ANTHROPIC_API_KEY loaded ({k[:8]}...{k[-4:]})")

PAPER_SCRIPTS = ROOT / ".agent" / "skills" / "paper-reader" / "scripts"
sys.path.insert(0, str(PAPER_SCRIPTS))
sys.path.insert(0, str(ROOT / "scripts"))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager

from api.routers import papers, notes, skills, index, settings   # ← added settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    (ROOT / "notes").mkdir(exist_ok=True)
    (ROOT / "implementations").mkdir(exist_ok=True)
    yield


app = FastAPI(title="anti-chaotic-ai API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(papers.router,   prefix="/api/papers",   tags=["papers"])
app.include_router(notes.router,    prefix="/api/notes",    tags=["notes"])
app.include_router(skills.router,   prefix="/api/skills",   tags=["skills"])
app.include_router(index.router,    prefix="/api/index",    tags=["index"])
app.include_router(settings.router, prefix="/api/settings", tags=["settings"])  # ← new

FRONTEND = ROOT / "frontend"
DIST     = FRONTEND / "dist"

if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")


@app.get("/notebook.html", include_in_schema=False)
async def serve_notebook():
    path = FRONTEND / "notebook.html"
    if not path.exists():
        raise HTTPException(status_code=404, detail="notebook.html not found")
    return FileResponse(path, media_type="text/html")


@app.get("/api/health")
async def health():
    return {"status": "ok", "api_key_set": bool(os.environ.get("ANTHROPIC_API_KEY"))}


@app.get("/{full_path:path}", include_in_schema=False)
async def serve_ui(full_path: str):
    if DIST.exists():
        f = DIST / full_path
        if f.exists() and f.is_file():
            return FileResponse(f)
        return FileResponse(DIST / "index.html")
    return FileResponse(FRONTEND / "index.html")
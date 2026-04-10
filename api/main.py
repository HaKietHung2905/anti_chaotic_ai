#!/usr/bin/env python3
"""
anti-chaotic-ai — FastAPI backend
Connects the browser UI to fetch_paper, summarize, autofill_note, index_notes scripts.

Run:
    uvicorn api.main:app --reload --port 8000
"""
from __future__ import annotations
import sys
import os
from pathlib import Path

# ── Path setup ────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent
PAPER_SCRIPTS = ROOT / ".agent" / "skills" / "paper-reader" / "scripts"
sys.path.insert(0, str(PAPER_SCRIPTS))
sys.path.insert(0, str(ROOT / "scripts"))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager

from api.routers import papers, notes, skills, index

# ── App ───────────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure notes/ and implementations/ exist
    (ROOT / "notes").mkdir(exist_ok=True)
    (ROOT / "implementations").mkdir(exist_ok=True)
    yield

app = FastAPI(
    title="anti-chaotic-ai API",
    version="1.0.0",
    description="Agent Skills Manager — paper fetching, summarizing, auto-fill, index generation",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(papers.router, prefix="/api/papers", tags=["papers"])
app.include_router(notes.router,  prefix="/api/notes",  tags=["notes"])
app.include_router(skills.router, prefix="/api/skills", tags=["skills"])
app.include_router(index.router,  prefix="/api/index",  tags=["index"])

# ── Serve frontend ────────────────────────────────────────────────────────────
FRONTEND = ROOT / "frontend" / "dist"
if FRONTEND.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND / "assets"), name="assets")

    @app.get("/", include_in_schema=False)
    async def serve_ui():
        return FileResponse(FRONTEND / "index.html")

@app.get("/api/health")
async def health():
    return {"status": "ok", "root": str(ROOT)}

@app.get("/", include_in_schema=False)
async def serve_ui():
    return FileResponse(ROOT / "frontend" / "index.html")
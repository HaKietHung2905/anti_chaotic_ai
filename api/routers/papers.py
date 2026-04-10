from __future__ import annotations
import asyncio
import concurrent.futures
import json
import sys
from pathlib import Path
from typing import AsyncGenerator, List, Optional

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agent" / "skills" / "paper-reader" / "scripts"))
from fetch_paper import fetch_arxiv_api, parse_arxiv_id
from summarize import generate_summary, slugify

router = APIRouter()
_executor = concurrent.futures.ThreadPoolExecutor()


async def _run(fn, *args):
    """asyncio.to_thread backport for Python 3.8."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(_executor, fn, *args)


class PaperOut(BaseModel):
    arxiv_id: str
    title: str
    authors: List[str]
    abstract: str
    published: str
    url: str
    pdf_url: str
    categories: List[str]


class SummarizeRequest(BaseModel):
    arxiv_id: str
    overwrite: bool = False


class SummarizeOut(BaseModel):
    slug: str
    path: str
    already_existed: bool


@router.get("/fetch", response_model=PaperOut)
async def fetch_paper(q: str = Query(..., description="arxiv ID or URL")):
    try:
        arxiv_id = parse_arxiv_id(q)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    try:
        paper = await _run(fetch_arxiv_api, arxiv_id)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))
    return PaperOut(**paper.__dict__)


@router.post("/summarize", response_model=SummarizeOut)
async def summarize_paper(req: SummarizeRequest):
    notes_dir = ROOT / "notes"
    try:
        arxiv_id = parse_arxiv_id(req.arxiv_id)
        paper = await _run(fetch_arxiv_api, arxiv_id)
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    slug = slugify(paper.title)
    output_path = notes_dir / f"{slug}.md"
    already_existed = output_path.exists()
    if already_existed and not req.overwrite:
        return SummarizeOut(slug=slug, path=str(output_path.relative_to(ROOT)), already_existed=True)
    await _run(generate_summary, paper, notes_dir)
    return SummarizeOut(slug=slug, path=str(output_path.relative_to(ROOT)), already_existed=already_existed)


@router.get("/fetch/stream")
async def fetch_paper_stream(q: str = Query(...)):
    async def generate() -> AsyncGenerator[str, None]:
        def sse(event, data): return f"event: {event}\ndata: {json.dumps(data)}\n\n"
        try:
            arxiv_id = parse_arxiv_id(q)
        except ValueError as e:
            yield sse("error", {"message": str(e)}); return
        yield sse("progress", {"step": "fetching", "message": f"Fetching {arxiv_id} from arxiv..."})
        await asyncio.sleep(0.1)
        try:
            paper = await _run(fetch_arxiv_api, arxiv_id)
        except RuntimeError as e:
            yield sse("error", {"message": str(e)}); return
        yield sse("paper", paper.__dict__)
        yield sse("progress", {"step": "saving", "message": "Scaffolding summary..."})
        await asyncio.sleep(0.1)
        notes_dir = ROOT / "notes"
        slug = slugify(paper.title)
        output_path = notes_dir / f"{slug}.md"
        already = output_path.exists()
        if not already:
            await _run(generate_summary, paper, notes_dir)
        yield sse("done", {"slug": slug, "path": f"notes/{slug}.md", "already_existed": already})
    return StreamingResponse(generate(), media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
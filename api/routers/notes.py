from __future__ import annotations
import asyncio
import concurrent.futures
import json
import os
import re
import sys
from pathlib import Path
from typing import AsyncGenerator, List, Optional

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
NOTES_DIR = ROOT / "notes"
sys.path.insert(0, str(ROOT / "scripts"))

router = APIRouter()
_executor = concurrent.futures.ThreadPoolExecutor()


async def _run(fn, *args):
    """asyncio.to_thread backport for Python 3.8."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(_executor, fn, *args)


class NoteItem(BaseModel):
    filename: str
    slug: str
    title: str
    arxiv_id: str
    arxiv_url: str
    published: str
    summarized: str
    authors: str
    categories: str
    tags: List[str]
    todo_count: int
    complete: bool


class NoteContent(BaseModel):
    filename: str
    content: str


class AutofillRequest(BaseModel):
    filenames: List[str]
    model: str = "claude-sonnet-4-20250514"
    dry_run: bool = False


def _parse_note(path: Path) -> Optional[NoteItem]:
    try:
        content = path.read_text(encoding="utf-8")
    except Exception:
        return None

    def field(label: str) -> str:
        m = re.search(rf"\*\*{label}\*\*:\s*(.+)", content)
        return m.group(1).strip() if m else ""

    title_m = re.search(r"^# (.+)$", content, re.MULTILINE)
    title = title_m.group(1).strip() if title_m else path.stem.replace("-", " ").title()

    arxiv_raw = field("arxiv")
    arxiv_id_m = re.search(r"\[(\d{4}\.\d{4,5})\]", arxiv_raw)
    arxiv_id = arxiv_id_m.group(1) if arxiv_id_m else ""
    arxiv_url = f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else ""

    tags_m = re.search(r"## Tags\n+(.+?)(?:\n|$)", content)
    tags: List[str] = []
    if tags_m:
        tags = [t for t in re.findall(r"`([^`]+)`", tags_m.group(1)) if t.upper() != "TODO"]

    todo_count = len(re.findall(r"\bTODO\b", content))

    return NoteItem(
        filename=path.name, slug=path.stem, title=title,
        arxiv_id=arxiv_id, arxiv_url=arxiv_url,
        published=field("Published"), summarized=field("Summarized"),
        authors=field("Authors"), categories=field("Categories"),
        tags=tags, todo_count=todo_count, complete=(todo_count == 0),
    )


@router.get("/", response_model=List[NoteItem])
async def list_notes(sort: str = Query("date", enum=["date", "title", "status"])):
    NOTES_DIR.mkdir(exist_ok=True)
    files = [p for p in NOTES_DIR.glob("*.md") if p.name.lower() != "readme.md"]
    items = [n for p in files if (n := _parse_note(p)) is not None]
    if sort == "title":
        items.sort(key=lambda n: n.title.lower())
    elif sort == "status":
        items.sort(key=lambda n: n.todo_count)
    else:
        items.sort(key=lambda n: n.summarized or n.published or "0", reverse=True)
    return items


@router.get("/{filename}", response_model=NoteContent)
async def get_note(filename: str):
    path = NOTES_DIR / filename
    if not path.exists() or path.suffix != ".md":
        raise HTTPException(status_code=404, detail=f"Note not found: {filename}")
    return NoteContent(filename=filename, content=path.read_text(encoding="utf-8"))


@router.delete("/{filename}")
async def delete_note(filename: str):
    path = NOTES_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="Note not found")
    path.unlink()
    return {"deleted": filename}


@router.post("/autofill/stream")
async def autofill_stream(req: AutofillRequest):
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")

    async def generate() -> AsyncGenerator[str, None]:
        def sse(event: str, data: dict) -> str:
            return f"event: {event}\ndata: {json.dumps(data)}\n\n"

        if not api_key:
            yield sse("error", {"message": "ANTHROPIC_API_KEY not set"}); return

        try:
            import anthropic as ac
        except ImportError:
            yield sse("error", {"message": "pip install anthropic"}); return

        client = ac.Anthropic(api_key=api_key)
        SYSTEM = (
            "You are an expert AI/ML researcher. Fill every TODO in the paper note. "
            "Be concise and precise. Use the abstract provided. "
            "Return the COMPLETE note markdown with all TODOs replaced. "
            "No preamble, no explanation, no markdown fences."
        )

        total = len(req.filenames)
        filled_total = 0

        for i, filename in enumerate(req.filenames):
            path = NOTES_DIR / filename
            if not path.exists():
                yield sse("warning", {"filename": filename, "message": "File not found, skipping"})
                continue

            content = path.read_text(encoding="utf-8")
            todo_count = len(re.findall(r"\bTODO\b", content))

            if todo_count == 0:
                yield sse("skip", {"filename": filename, "message": "No TODOs, skipping"})
                continue

            arxiv_m = re.search(r"\[(\d{4}\.\d{4,5})\]", content)
            arxiv_id = arxiv_m.group(1) if arxiv_m else ""
            abstract = ""

            if arxiv_id:
                yield sse("progress", {"filename": filename, "step": "fetching",
                    "message": f"Fetching abstract for {arxiv_id}...", "index": i, "total": total})
                try:
                    sys.path.insert(0, str(ROOT / ".agent" / "skills" / "paper-reader" / "scripts"))
                    from fetch_paper import fetch_arxiv_api  # noqa
                    paper = await _run(fetch_arxiv_api, arxiv_id)
                    abstract = paper.abstract
                except Exception as e:
                    yield sse("warning", {"filename": filename, "message": f"No abstract: {e}"})

            yield sse("progress", {"filename": filename, "step": "filling",
                "message": f"Calling Claude ({req.model})...",
                "todo_count": todo_count, "index": i, "total": total})

            user_msg = (
                f"Abstract:\n<abstract>\n{abstract}\n</abstract>\n\n"
                f"Note:\n<note>\n{content}\n</note>\n\nReturn the complete filled note."
            )

            try:
                _model = req.model
                response = await _run(
                    lambda: client.messages.create(
                        model=_model, max_tokens=4096, system=SYSTEM,
                        messages=[{"role": "user", "content": user_msg}],
                    )
                )
                filled = response.content[0].text.strip()
                filled = re.sub(r"^```markdown\n?", "", filled)
                filled = re.sub(r"\n?```$", "", filled)

                remaining = len(re.findall(r"\bTODO\b", filled))
                filled_count = todo_count - remaining
                filled_total += filled_count

                if not req.dry_run:
                    path.with_suffix(".md.bak").write_text(content, encoding="utf-8")
                    path.write_text(filled, encoding="utf-8")

                yield sse("filled", {"filename": filename, "filled_count": filled_count,
                    "remaining": remaining, "dry_run": req.dry_run, "index": i, "total": total})

            except Exception as e:
                yield sse("error", {"filename": filename, "message": str(e)})

        if not req.dry_run and filled_total > 0:
            yield sse("progress", {"step": "index", "message": "Regenerating notes/README.md..."})
            try:
                from index_notes import render_readme, parse_note  # noqa
                note_files = [p for p in NOTES_DIR.glob("*.md") if p.name.lower() != "readme.md"]
                entries = [e for p in note_files if (e := parse_note(p)) is not None]
                (NOTES_DIR / "README.md").write_text(render_readme(entries, sort="date"), encoding="utf-8")
                yield sse("index_done", {"message": "notes/README.md updated"})
            except Exception as e:
                yield sse("warning", {"message": f"Index failed: {e}"})

        yield sse("done", {"total_filled": filled_total, "files": len(req.filenames)})

    return StreamingResponse(generate(), media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
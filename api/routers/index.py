"""
/api/index — generate notes/README.md
"""
from __future__ import annotations
import sys
from pathlib import Path

from fastapi import APIRouter, Query
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
NOTES_DIR = ROOT / "notes"
sys.path.insert(0, str(ROOT / "scripts"))

router = APIRouter()


class IndexResult(BaseModel):
    path: str
    total: int
    complete: int
    in_progress: int
    tags: dict[str, int]
    preview: str          # first 2000 chars of README
    dry_run: bool


@router.post("/generate", response_model=IndexResult)
async def generate_index(
    sort: str = Query("date", enum=["date", "title", "category"]),
    dry_run: bool = Query(False),
):
    """Generate notes/README.md index."""
    from index_notes import parse_note, render_readme

    NOTES_DIR.mkdir(exist_ok=True)
    files = [p for p in NOTES_DIR.glob("*.md") if p.name.lower() != "readme.md"]
    entries = [e for p in files if (e := parse_note(p)) is not None]

    readme = render_readme(entries, sort=sort)

    if not dry_run:
        (NOTES_DIR / "README.md").write_text(readme, encoding="utf-8")

    # Build tag counts
    tags: dict[str, int] = {}
    for e in entries:
        for t in e.tags:
            tags[t] = tags.get(t, 0) + 1

    return IndexResult(
        path="notes/README.md",
        total=len(entries),
        complete=sum(1 for e in entries if not e.has_todos),
        in_progress=sum(1 for e in entries if e.has_todos),
        tags=dict(sorted(tags.items(), key=lambda x: -x[1])),
        preview=readme[:2000],
        dry_run=dry_run,
    )


@router.get("/readme")
async def get_readme():
    """Get current notes/README.md content."""
    path = NOTES_DIR / "README.md"
    if not path.exists():
        return {"content": "", "exists": False}
    return {"content": path.read_text(encoding="utf-8"), "exists": True}
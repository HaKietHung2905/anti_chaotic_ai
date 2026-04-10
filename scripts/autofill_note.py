#!/usr/bin/env python3
"""
Auto-fill TODO sections in a paper note using Claude API.
Fetches the full paper abstract from arxiv, then asks Claude to fill
every TODO section based on the paper content.

Usage:
    python scripts/autofill_note.py notes/react-synergizing-reasoning-and-acting-in-language-models.md
    python scripts/autofill_note.py notes/react-*.md --dry-run
    python scripts/autofill_note.py notes/react-*.md --provider claude   (default)

Requirements:
    pip install anthropic
    export ANTHROPIC_API_KEY=sk-ant-...
"""
from __future__ import annotations
import os
import re
import sys
import json
import argparse
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".agent" / "skills" / "paper-reader" / "scripts"))

try:
    from fetch_paper import fetch_arxiv_api, parse_arxiv_id, Paper
except ImportError:
    print("❌ Could not import fetch_paper.py. Make sure the path is correct.")
    sys.exit(1)

try:
    import anthropic
except ImportError:
    print("❌ anthropic package not installed. Run: pip install anthropic")
    sys.exit(1)


# ── Prompt ────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """
You are an expert AI/ML researcher assistant. Your job is to read a research paper's
metadata and abstract, then fill in the sections of a structured paper summary note.

Rules:
- Be concise and precise. No fluff.
- Use bullet points only inside the designated sections.
- For Results: use real numbers from the abstract if available; otherwise write "See paper Table X".
- For Tags: pick 3-5 lowercase tags relevant to the paper (e.g. `reasoning` `llm` `agent` `rl` `nlp`).
- For Code: search your knowledge for the official GitHub repo if you know it.
- For My Notes & Relevance: write from the perspective of an AI engineer building LLM agents.
- Do NOT change any metadata fields (arxiv, authors, published, etc.).
- Do NOT add new sections.
- Return the COMPLETE note with all TODOs replaced. Keep all existing non-TODO content intact.
- Preserve the exact markdown structure including the HTML comment at the top.
""".strip()

USER_PROMPT_TEMPLATE = """
Here is the paper note to fill in. Replace every TODO with real content.

Paper abstract (full):
<abstract>
{abstract}
</abstract>

Paper note (fill all TODOs):
<note>
{note_content}
</note>

Return the complete filled note as raw markdown. No preamble, no explanation.
""".strip()


# ── Core ──────────────────────────────────────────────────────────────────────

def extract_arxiv_id(note_content: str) -> str | None:
    """Extract arxiv ID from note frontmatter."""
    m = re.search(r"\[(\d{4}\.\d{4,5})\]\(https://arxiv\.org", note_content)
    return m.group(1) if m else None


def fetch_full_abstract(arxiv_id: str) -> str:
    """Fetch full abstract from arxiv API."""
    try:
        paper = fetch_arxiv_api(arxiv_id)
        return paper.abstract
    except Exception as e:
        print(f"  ⚠️  Could not fetch abstract for {arxiv_id}: {e}")
        return ""


def count_todos(content: str) -> int:
    return len(re.findall(r"\bTODO\b", content))


def autofill_with_claude(note_content: str, abstract: str, model: str) -> str:
    """Call Claude API to fill TODOs in the note."""
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))

    user_msg = USER_PROMPT_TEMPLATE.format(
        abstract=abstract,
        note_content=note_content,
    )

    print(f"  🤖 Calling Claude ({model})...")
    response = client.messages.create(
        model=model,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_msg}],
    )

    filled = response.content[0].text.strip()

    # Strip accidental markdown fences if model wraps output
    filled = re.sub(r"^```markdown\n?", "", filled)
    filled = re.sub(r"\n?```$", "", filled)

    return filled


def process_note(
    note_path: Path,
    model: str,
    dry_run: bool,
    force: bool,
) -> bool:
    """Process a single note file. Returns True on success."""
    print(f"\n📄 {note_path.name}")

    content = note_path.read_text(encoding="utf-8")
    todo_count = count_todos(content)

    if todo_count == 0:
        print(f"  ✅ No TODOs found — skipping.")
        return True

    print(f"  📝 Found {todo_count} TODO(s)")

    # Extract arxiv ID
    arxiv_id = extract_arxiv_id(content)
    if not arxiv_id:
        print(f"  ❌ Could not find arxiv ID in note — skipping.")
        return False

    print(f"  🔍 arxiv ID: {arxiv_id}")

    # Fetch abstract
    abstract = fetch_full_abstract(arxiv_id)
    if not abstract:
        print(f"  ⚠️  No abstract fetched — Claude will work from note content only.")

    # Autofill
    try:
        filled_content = autofill_with_claude(content, abstract, model)
    except anthropic.AuthenticationError:
        print("  ❌ Invalid API key. Set ANTHROPIC_API_KEY environment variable.")
        return False
    except anthropic.RateLimitError:
        print("  ❌ Rate limit hit. Wait a moment and retry.")
        return False
    except Exception as e:
        print(f"  ❌ Claude API error: {e}")
        return False

    remaining_todos = count_todos(filled_content)
    filled_count = todo_count - remaining_todos
    print(f"  ✨ Filled {filled_count}/{todo_count} TODOs "
          f"({remaining_todos} remaining)")

    if dry_run:
        print(f"\n{'─'*60}")
        print(filled_content[:2000])
        if len(filled_content) > 2000:
            print(f"\n  ... (truncated, {len(filled_content)} chars total)")
        print(f"{'─'*60}")
        print("  [dry-run] Not writing to file.")
    else:
        # Backup original
        backup_path = note_path.with_suffix(".md.bak")
        backup_path.write_text(content, encoding="utf-8")
        print(f"  💾 Backup: {backup_path.name}")

        # Write filled note
        note_path.write_text(filled_content, encoding="utf-8")
        print(f"  ✅ Saved: {note_path.name}")

    return True


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Auto-fill paper note TODOs using Claude."
    )
    parser.add_argument(
        "notes",
        nargs="+",
        help="Path(s) to note .md file(s), e.g. notes/react-*.md"
    )
    parser.add_argument(
        "--model",
        default="claude-sonnet-4-20250514",
        help="Claude model to use (default: claude-sonnet-4-20250514)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview output without writing to file"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-fill even if no TODOs remain"
    )
    args = parser.parse_args()

    # Check API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("❌ ANTHROPIC_API_KEY not set.")
        print("   export ANTHROPIC_API_KEY=sk-ant-...")
        sys.exit(1)

    note_paths = [Path(p) for p in args.notes]
    missing = [p for p in note_paths if not p.exists()]
    if missing:
        for p in missing:
            print(f"❌ File not found: {p}")
        sys.exit(1)

    print(f"🧠 auto-fill: {len(note_paths)} note(s) | model: {args.model}"
          + (" | DRY RUN" if args.dry_run else ""))

    success = 0
    for path in note_paths:
        ok = process_note(
            note_path=path,
            model=args.model,
            dry_run=args.dry_run,
            force=args.force,
        )
        if ok:
            success += 1

    print(f"\n{'─'*50}")
    print(f"Done: {success}/{len(note_paths)} note(s) processed.")

    # Regenerate index
    if not args.dry_run and success > 0:
        index_script = ROOT / "scripts" / "index_notes.py"
        if index_script.exists():
            print("\n📚 Regenerating notes/README.md...")
            import subprocess
            subprocess.run([sys.executable, str(index_script)], check=False)


if __name__ == "__main__":
    main()
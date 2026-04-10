#!/usr/bin/env python3
"""
Generate a structured summary scaffold for an arxiv paper.
Fetches metadata and pre-fills the summary template, saving to notes/.

Usage: python summarize.py <arxiv_id_or_url>
       python summarize.py 1706.03762
"""
from __future__ import annotations
import os
import re
import sys
import datetime
from pathlib import Path

# Allow running from any directory
ROOT = Path(__file__).resolve().parents[4]  # anti-chaotic-ai root
sys.path.insert(0, str(Path(__file__).parent))
from fetch_paper import parse_arxiv_id, fetch_arxiv_api, Paper


TEMPLATE = """\
# {title}

**arxiv**: [{arxiv_id}]({url})  
**PDF**: {pdf_url}  
**Published**: {published}  
**Authors**: {authors}  
**Categories**: {categories}  
**Summarized**: {today}

---

## Problem

> What specific problem does this paper solve?

TODO

---

## Key Contribution

> The main idea in 1-2 sentences. What's new compared to prior work?

TODO

---

## Method

> How does it work? Include key equations if central to the idea.

TODO

---

## Architecture / Algorithm

> Diagram description or pseudocode if relevant.

```
TODO
```

---

## Results

> Main benchmark numbers vs. prior SOTA. Copy the most important table.

| Benchmark | Prior SOTA | This Paper | Δ |
|---|---|---|---|
| TODO | - | - | - |

---

## Limitations

> What does the paper admit it cannot handle? What are the failure modes?

TODO

---

## My Notes & Relevance

> Why does this paper matter for your work? What would you use from it?

TODO

---

## Code

- Official: TODO (check paper / search GitHub)
- Related implementations: TODO

---

## Tags

`TODO` `TODO` `TODO`
"""


def slugify(title: str) -> str:
    """Convert paper title to a filename-safe slug."""
    slug = title.lower()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"\s+", "-", slug.strip())
    slug = re.sub(r"-+", "-", slug)
    return slug[:80]  # max 80 chars


def generate_summary(paper: Paper, output_dir: Path) -> Path:
    """Fill template with paper metadata and save to notes/."""
    output_dir.mkdir(parents=True, exist_ok=True)

    slug = slugify(paper.title)
    output_path = output_dir / f"{slug}.md"

    if output_path.exists():
        print(f"⚠️  Summary already exists: {output_path}")
        overwrite = input("Overwrite? [y/N]: ").strip().lower()
        if overwrite != "y":
            print("Skipped.")
            return output_path

    content = TEMPLATE.format(
        title=paper.title,
        arxiv_id=paper.arxiv_id,
        url=paper.url,
        pdf_url=paper.pdf_url,
        published=paper.published,
        authors=", ".join(paper.authors[:8]) + (f" +{len(paper.authors)-8} more" if len(paper.authors) > 8 else ""),
        categories=", ".join(paper.categories[:5]),
        today=datetime.date.today().isoformat(),
    )

    # Prepend abstract as a comment for reference
    content = f"<!-- Abstract: {paper.abstract[:500]}... -->\n\n" + content

    output_path.write_text(content, encoding="utf-8")
    return output_path


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python summarize.py <arxiv_id_or_url>")
        print("Example: python summarize.py 1706.03762")
        sys.exit(1)

    raw = sys.argv[1]

    # Resolve notes directory relative to repo root
    notes_dir = ROOT / "notes"

    try:
        arxiv_id = parse_arxiv_id(raw)
        print(f"📥 Fetching paper {arxiv_id}...")
        paper = fetch_arxiv_api(arxiv_id)

        print(f"📄 {paper.title}")
        print(f"👥 {', '.join(paper.authors[:3])}" +
              (f" +{len(paper.authors)-3} more" if len(paper.authors) > 3 else ""))

        output_path = generate_summary(paper, notes_dir)
        print(f"\n✅ Summary scaffold saved to: {output_path}")
        print(f"   → Open and fill in the TODO sections.")

    except (ValueError, RuntimeError) as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
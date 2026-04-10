#!/usr/bin/env python3
"""
Fetch and display metadata for an arxiv paper.
Usage: python fetch_paper.py <arxiv_id_or_url>
       python fetch_paper.py 1706.03762
       python fetch_paper.py https://arxiv.org/abs/2210.03629
"""
from __future__ import annotations
import re
import sys
import json
import urllib.request
import urllib.error
from dataclasses import dataclass, asdict


@dataclass
class Paper:
    arxiv_id: str
    title: str
    authors: list[str]
    abstract: str
    published: str
    url: str
    pdf_url: str
    categories: list[str]


def parse_arxiv_id(input_str: str) -> str:
    """Extract arxiv ID from a URL or raw ID string."""
    input_str = input_str.strip()
    match = re.search(r"(\d{4}\.\d{4,5})(v\d+)?", input_str)
    if match:
        return match.group(1)
    raise ValueError(f"Could not parse arxiv ID from: {input_str}")


def fetch_arxiv_api(arxiv_id: str) -> Paper:
    """Fetch paper metadata from arxiv API."""
    url = f"https://export.arxiv.org/api/query?id_list={arxiv_id}&start=0&max_results=1"
    req = urllib.request.Request(url, headers={"User-Agent": "anti-chaotic-ai/1.0"})

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            xml = resp.read().decode("utf-8")
    except urllib.error.URLError as e:
        raise RuntimeError(f"Network error fetching paper: {e}") from e

    def extract(tag: str, text: str, index: int = 0) -> str:
        matches = re.findall(rf"<{tag}[^>]*>(.*?)</{tag}>", text, re.DOTALL)
        if index < len(matches):
            return matches[index].strip()
        return ""

    # The feed's first <title> is the query URL — the paper title is the second one
    raw_title = re.sub(r"\s+", " ", extract("title", xml, index=1)).strip()
    title = re.sub(r"^Title:\s*", "", raw_title)
    title = title.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")

    abstract = re.sub(r"\s+", " ", extract("summary", xml, index=0)).strip()
    abstract = abstract.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    published = extract("published", xml, index=0)[:10]  # YYYY-MM-DD

    # Authors — parse <author><name>...</name></author>
    author_blocks = re.findall(r"<author>(.*?)</author>", xml, re.DOTALL)
    authors = []
    for block in author_blocks:
        name = re.search(r"<name>(.*?)</name>", block)
        if name:
            authors.append(name.group(1).strip())

    # Categories
    categories = re.findall(r'<category term="([^"]+)"', xml)

    return Paper(
        arxiv_id=arxiv_id,
        title=title,
        authors=authors,
        abstract=abstract,
        published=published,
        url=f"https://arxiv.org/abs/{arxiv_id}",
        pdf_url=f"https://arxiv.org/pdf/{arxiv_id}.pdf",
        categories=categories,
    )


def display_paper(paper: Paper) -> None:
    """Print full paper details to console."""
    sep = "─" * 70
    print(f"\n{sep}")
    print(f"📄  {paper.title}")
    print(sep)

    # Authors — show all, wrap every 3
    author_lines = [
        ", ".join(paper.authors[i:i+3])
        for i in range(0, len(paper.authors), 3)
    ]
    label = "👥  Authors   :"
    for i, line in enumerate(author_lines):
        prefix = label if i == 0 else " " * len(label)
        print(f"{prefix} {line}")

    print(f"📅  Published : {paper.published}")
    print(f"🏷   Categories: {', '.join(paper.categories)}")
    print(f"🔗  URL       : {paper.url}")
    print(f"📥  PDF       : {paper.pdf_url}")

    print(f"\n📝  Abstract:\n")
    # Word-wrap abstract at 80 chars
    words = paper.abstract.split()
    line, lines = [], []
    for w in words:
        if sum(len(x) + 1 for x in line) + len(w) > 80:
            lines.append(" ".join(line))
            line = [w]
        else:
            line.append(w)
    if line:
        lines.append(" ".join(line))
    for l in lines:
        print(f"  {l}")

    print(f"\n{sep}\n")


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python fetch_paper.py <arxiv_id_or_url>")
        print("Example: python fetch_paper.py 1706.03762")
        sys.exit(1)

    raw = sys.argv[1]
    output_json = "--json" in sys.argv

    try:
        arxiv_id = parse_arxiv_id(raw)
        print(f"\n  arXiv Query: id_list={arxiv_id}&start=0&max_results=1")
        paper = fetch_arxiv_api(arxiv_id)

        if output_json:
            print(json.dumps(asdict(paper), indent=2))
        else:
            display_paper(paper)

    except (ValueError, RuntimeError) as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
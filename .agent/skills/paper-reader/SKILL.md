---
name: paper-reader
description: Use when asked to read, fetch, parse, or summarize any AI/ML research paper from arxiv or a URL. Triggers: paper, arxiv, read paper, summarize paper, research, what does this paper say, explain this paper.
license: MIT
metadata:
  author: your-github-username
  version: "1.0"
---

# Paper Reading Standards

## Workflow

1. Check `notes/` directory first — paper may already be summarized.
2. If not found, run `scripts/fetch_paper.py <arxiv_id_or_url>` to retrieve metadata and abstract.
3. Read the paper using `scripts/summarize.py` or manually following the reading order below.
4. Fill `assets/summary-template.md` with all required sections.
5. Save completed summary to `notes/<slug>.md` where slug = lowercase-hyphenated paper title.

## Reading Order (Efficient)

Read in this order — do NOT read linearly start to finish:

1. **Title + Abstract** — understand the claim
2. **Figures** — especially Figure 1 (usually the architecture overview)
3. **Introduction** — understand the problem and motivation
4. **Conclusion** — understand what was proven
5. **Results tables** — see benchmark numbers before reading method
6. **Method / Architecture** — now understand HOW it works
7. **Related Work** — understand the research landscape
8. **Appendix** — only if implementation details are needed

## Summary Requirements

Every summary in `notes/` MUST include:

| Section | What to Write |
|---|---|
| **Problem** | What specific problem does this paper solve? |
| **Key Contribution** | Main idea in 1-2 sentences (the "what's new") |
| **Method** | How it works — include key equations if central to the idea |
| **Results** | Main benchmark numbers vs. prior SOTA |
| **Limitations** | What does the paper admit it cannot do? |
| **Relevance** | Why does this matter for your work? |
| **Code** | Link to official code if available |

## Naming Convention

```
notes/
  attention-is-all-you-need.md
  react-synergizing-reasoning-acting.md
  toolformer-language-models-can-teach-themselves.md
```

## Quick Fetch Commands

```bash
# By arxiv ID
python .agent/skills/paper-reader/scripts/fetch_paper.py 1706.03762

# By full URL
python .agent/skills/paper-reader/scripts/fetch_paper.py https://arxiv.org/abs/2210.03629

# Fetch + auto-summarize outline
python .agent/skills/paper-reader/scripts/summarize.py 1706.03762
```

## See Also

- `assets/summary-template.md` — fill this for every paper
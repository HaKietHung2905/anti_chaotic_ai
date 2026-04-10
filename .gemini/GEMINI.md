# Gemini CLI / Antigravity — anti-chaotic-ai

Skills are in `.agent/skills/` (project) or `~/.gemini/skills/` (global).
Load the relevant skill based on task context.

## Skill Routing

| Task | Load Skill |
|---|---|
| Designing an AI agent or multi-agent system | `ai-agent-architect` |
| Reading or summarizing a research paper | `paper-reader` |
| Implementing a paper algorithm in Python | `paper-implementer` |
| Writing or optimizing prompts | `prompt-engineer` |

## Rules

- Read `SKILL.md` before starting any task in that domain.
- Save paper summaries to `notes/<slug>.md`.
- Check `notes/` before fetching a paper — it may already be summarized.
- Python files must include type hints.
- Run `python scripts/validate_all.py` before committing.
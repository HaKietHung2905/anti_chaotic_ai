# Claude Code — anti-chaotic-ai

This repo provides modular Agent Skills for AI research and development work.
Skills are in `.agent/skills/`. Load the relevant skill based on the task context — do NOT load all skills at once.

## Skills Available

### ai-agent-architect
**Load when**: designing agents, multi-agent systems, orchestration patterns, tool use, agent memory, agent evaluation.
**Trigger keywords**: agent, orchestration, multi-agent, ReAct, plan-and-execute, tool call, workflow, LangGraph, AutoGen.

### paper-reader
**Load when**: asked to read, fetch, parse, or summarize any AI/ML research paper from arxiv or a URL.
**Trigger keywords**: paper, arxiv, summarize paper, read paper, research, what does this paper say.

### paper-implementer
**Load when**: translating a paper into code, reproducing results, implementing an algorithm from a paper.
**Trigger keywords**: implement paper, reproduce, replicate, code from paper, paper to code, from the paper.

### prompt-engineer
**Load when**: writing system prompts, designing few-shot examples, managing context windows, prompt optimization.
**Trigger keywords**: prompt, system prompt, few-shot, context window, chain of thought, instruction tuning.

## Global Rules

- Always read `SKILL.md` of the relevant skill before starting any task.
- Paper summaries must be saved to `notes/<slug>.md` using `assets/summary-template.md`.
- Never hardcode API keys. Use environment variables.
- Python code must include type hints and docstrings.
- Use `scripts/validate_all.py` before committing new or updated skills.

## Notes Directory

`notes/` contains previously summarized papers. Always check here before re-fetching a paper.
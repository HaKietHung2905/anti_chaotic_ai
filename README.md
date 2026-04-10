# 🧠 anti-chaotic-ai

> Modular Agent Skills for Claude Code & Gemini CLI — focused on AI Agents, AI Papers, and Prompt Engineering.

## What is this?

Instead of writing one giant `CLAUDE.md` that agents forget halfway through, this repo packages your AI knowledge into **small, focused skills** that load on demand.

## Skills

| Skill | Trigger Keywords | Purpose |
|---|---|---|
| `ai-agent-architect` | agent, orchestration, multi-agent, ReAct, tool call | Design AI agents & multi-agent systems |
| `paper-reader` | paper, arxiv, summarize, read paper | Fetch & summarize AI/ML research papers |
| `paper-implementer` | implement paper, reproduce, code from paper | Translate papers into working Python |
| `prompt-engineer` | prompt, system prompt, few-shot, context window | Design prompts & context strategies |

## 🚀 Run API Server (FastAPI + Uvicorn)

This project includes a FastAPI backend for exposing agent skills via an API.

### Start the server


```bash
uvicorn api.main:app --reload --port 8000
```

## Install

### Claude Code
```bash
# Copy .agent folder into your project
cp -r /path/to/anti-chaotic-ai/.agent ./your-project/.agent

# Or use globally via symlink
ln -s /path/to/anti-chaotic-ai/.agent ~/.claude/skills
```

### Gemini CLI / Antigravity
```bash
# Global install
cp -r .agent/skills/* ~/.gemini/skills/

# Or per-project
cp -r .agent ./your-project/
```

### Via playbooks (if published)
```bash
npx playbooks add skill your-username/anti-chaotic-ai --skill ai-agent-architect
npx playbooks add skill your-username/anti-chaotic-ai --skill paper-reader
npx playbooks add skill your-username/anti-chaotic-ai --skill paper-implementer
npx playbooks add skill your-username/anti-chaotic-ai --skill prompt-engineer
```

## Usage Examples

```
"Design a ReAct agent that can search the web and write code"
→ ai-agent-architect activates

"Read and summarize arxiv paper 2310.06825"
→ paper-reader activates, saves to notes/

"Implement the attention mechanism from notes/attention-is-all-you-need.md"
→ paper-implementer activates

"Write a system prompt for a SQL assistant"
→ prompt-engineer activates
```

## Add a New Skill

```bash
python scripts/new_skill.py my-skill-name
# Edit .agent/skills/my-skill-name/SKILL.md
python scripts/validate_all.py
```

## Validate All Skills

```bash
python scripts/validate_all.py
```

## Structure

```
anti-chaotic-ai/
├── README.md
├── CLAUDE.md                          # Bootstrap for Claude Code
├── .gemini/
│   └── GEMINI.md                      # Bootstrap for Gemini CLI
├── .agent/
│   └── skills/
│       ├── ai-agent-architect/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   └── agent-patterns.md
│       │   └── assets/
│       │       └── agent-template.py
│       ├── paper-reader/
│       │   ├── SKILL.md
│       │   ├── scripts/
│       │   │   ├── fetch_paper.py
│       │   │   └── summarize.py
│       │   └── assets/
│       │       └── summary-template.md
│       ├── paper-implementer/
│       │   ├── SKILL.md
│       │   ├── scripts/
│       │   │   └── scaffold_impl.py
│       │   └── references/
│       │       └── impl-checklist.md
│       └── prompt-engineer/
│           ├── SKILL.md
│           ├── references/
│           │   └── prompt-patterns.md
│           └── assets/
│               └── system-prompt-template.md
├── notes/                             # Auto-generated paper summaries
└── scripts/
    ├── new_skill.py
    └── validate_all.py
```


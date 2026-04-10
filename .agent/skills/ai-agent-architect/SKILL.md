---
name: ai-agent-architect
description: Use when designing AI agents, multi-agent systems, choosing orchestration patterns, implementing tool use, agent memory, or agent evaluation. Triggers: agent, orchestration, multi-agent, ReAct, plan-and-execute, tool call, LangGraph, AutoGen, workflow.
license: MIT
metadata:
  author: your-github-username
  version: "1.0"
---

# AI Agent Architecture Standards

## Core Agent Patterns

### 1. ReAct (Reason + Act)
Best for: tool-using agents, Q&A with retrieval, code execution.
```
Thought → Action → Observation → Thought → ...
```
- Stop condition: answer found OR max iterations reached
- Tools must return structured, parseable output

### 2. Plan-and-Execute
Best for: long multi-step tasks, software development agents.
```
Planner (LLM) → Task List → Executor (per task) → Replanner if needed
```
- Planner runs once; Executor runs independently per task
- Re-plan when executor hits unexpected errors

### 3. Reflexion
Best for: tasks with verifiable output (code, math, structured data).
```
Actor → Output → Evaluator → Reflective feedback → Actor (retry)
```
- Max 3 reflection rounds before escalating to human
- Store reflections in memory for future runs

### 4. Multi-Agent (Router + Specialists)
Best for: broad domains where one agent can't hold all context.
```
Router → [SpecialistA | SpecialistB | SpecialistC] → Aggregator
```
- Router decides based on intent classification
- Specialists are stateless and focused
- Aggregator merges results

## Agent Design Checklist

Before building any agent:
- [ ] Define: inputs, outputs, success criteria
- [ ] Choose pattern (ReAct / Plan-Execute / Reflexion / Multi-agent)
- [ ] List all required tools with input/output schemas
- [ ] Define stop conditions (prevent infinite loops)
- [ ] Define fallback behavior when tools fail
- [ ] Plan memory: session-only or persistent?

## Tool Design Standards

```python
# Every tool must follow this contract:
def tool_name(param: str) -> dict:
    """
    One-line description for the agent (this is what the agent reads).
    
    Args:
        param: What this parameter is for.
    
    Returns:
        {"status": "ok"|"error", "result": ..., "error": "..."}
    """
```

Rules:
- Tool descriptions are for the agent, not the developer — be precise
- Always return `status` field so agents can handle errors gracefully
- Tools must be atomic (one responsibility each)
- Avoid tools that have side effects unless clearly named (e.g. `send_email`)

## Memory Patterns

| Type | Use Case | Implementation |
|---|---|---|
| In-context | Short session state | Append to messages list |
| External (vector) | Long-term semantic recall | ChromaDB / Pinecone |
| External (key-value) | Exact fact recall | Redis / SQLite |
| Episodic | Learn from past runs | JSON logs + retrieval |

## Agent Evaluation

Always measure:
- **Task completion rate** — did it finish the task correctly?
- **Tool call accuracy** — did it call the right tools with right params?
- **Hallucination rate** — did it fabricate tool results or facts?
- **Efficiency** — how many LLM calls per task?

## See Also

- `references/agent-patterns.md` — deeper dives with code examples
- `assets/agent-template.py` — boilerplate to start from
---
name: prompt-engineer
description: Use when designing system prompts, few-shot examples, chain-of-thought prompts, or managing context windows for LLM applications. Triggers: prompt, system prompt, few-shot, context window, chain of thought, instruction, context engineering.
license: MIT
metadata:
  author: your-github-username
  version: "1.0"
---

# Prompt Engineering Standards

## Core Patterns

### Chain-of-Thought (CoT)
Best for: multi-step reasoning, math, logic.
```
"Think through this step by step before giving your answer."
"Let's work through this carefully:"
```
- Zero-shot CoT: just append "Think step by step"
- Few-shot CoT: provide 3-5 examples with reasoning chains shown

### ReAct
Best for: agents that need to use tools and reason about results.
```
Thought: [what to do and why]
Action: [tool to call]
Action Input: [tool parameters]
Observation: [result — filled by system]
Thought: [next step based on observation]
Final Answer: [conclusion]
```

### Self-Consistency
Best for: tasks with a single correct answer (math, code).
- Sample 5-10 outputs at temperature 0.7
- Take majority vote
- ~10-20% accuracy boost on reasoning tasks

### Few-Shot
Best for: format control, domain-specific output.
- 3-5 examples beats 10+ (diminishing returns)
- Order matters: put the most representative example last
- Negative examples (what NOT to do) can help too

### Meta-Prompting
Best for: complex decomposition tasks.
- Ask the model to generate its own prompt/plan first
- Then execute the plan in a second call

---

## System Prompt Structure

Use this structure for all system prompts:

```markdown
# Role
You are a [specific role] that [core purpose].
[One sentence on what makes this agent special/constrained.]

# Context
[Background information the model needs.]
[Keep minimal — only what affects behavior.]

# Instructions
1. [What to do, in priority order]
2. [Step or constraint]
3. [Step or constraint]

# Output Format
[Exact format. Include example if non-obvious.]
[Specify: JSON / markdown / plain text / XML]

# Constraints
- [Hard rule — what NOT to do]
- [Hard rule]
```

Rules:
- Put most critical instructions first (primacy effect)
- Repeat the most important constraint at the end (recency effect)
- Be explicit about format — agents guess wrong when ambiguous
- Avoid negations when possible: "respond in English" not "don't respond in other languages"

---

## Context Window Strategy

### Priority Order (what to include, in order of importance)
1. Task definition (always)
2. Output format (always)
3. Retrieved context (RAG results, top-k only)
4. Conversation history (compressed)
5. Few-shot examples (2-3 max)
6. Background reference (load only when needed)

### Compression Techniques
```python
# Instead of full conversation history:
history = [{"role": "user", "content": "..."}, ...]

# Compress to summary after N turns:
summary = "User is building a FastAPI backend. Decided to use PostgreSQL. Auth is done."
recent = history[-4:]  # Keep only last 4 turns
```

### XML Tags for Structure
```xml
<context>
  <user_profile>Senior developer, Python expert</user_profile>
  <current_task>Implement OAuth2 login</current_task>
</context>

<examples>
  <example>
    <input>...</input>
    <output>...</output>
  </example>
</examples>

<instructions>
  Follow the examples above. Output only the code.
</instructions>
```

---

## Evaluation Checklist

Before shipping a prompt:
- [ ] Test on 10+ diverse inputs
- [ ] Test edge cases: empty input, very long input, adversarial input
- [ ] Check format compliance rate (does it always follow the output format?)
- [ ] Measure on a held-out eval set if possible
- [ ] Compare against a simpler baseline prompt

---

## See Also

- `references/prompt-patterns.md` — pattern catalog with examples
- `assets/system-prompt-template.md` — blank template to start from
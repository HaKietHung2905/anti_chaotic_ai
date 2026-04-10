# Agent Patterns — Deep Reference

## ReAct Implementation

```python
REACT_SYSTEM_PROMPT = """
You are an agent with access to tools. Use this format strictly:

Thought: [your reasoning about what to do]
Action: [tool_name]
Action Input: [input to the tool as JSON]
Observation: [result from tool — filled by system]
... (repeat Thought/Action/Observation as needed)
Thought: I now have enough information to answer.
Final Answer: [your answer]
"""
```

Key implementation notes:
- Parse `Action:` and `Action Input:` with regex, not LLM
- Inject `Observation:` from actual tool result
- Set `max_iterations=10` as hard stop
- If agent outputs `Final Answer:` stop immediately

---

## Plan-and-Execute Implementation

```python
PLANNER_PROMPT = """
Given the objective below, produce a numbered task list.
Each task must be independently executable.
Output JSON: {"tasks": ["task1", "task2", ...]}

Objective: {objective}
"""

EXECUTOR_PROMPT = """
Complete this task using available tools.
Task: {task}
Previous results: {context}
"""
```

Key implementation notes:
- Run executor tasks sequentially (dependencies) or in parallel (independent)
- Pass completed task results as context to subsequent tasks
- Replanner triggers when executor returns `{"status": "blocked"}`

---

## Reflexion Implementation

```python
EVALUATOR_PROMPT = """
Evaluate the following output against the task requirements.
Task: {task}
Output: {output}

Respond with JSON:
{
  "passed": true|false,
  "score": 0-10,
  "feedback": "specific critique",
  "suggestions": ["improvement 1", "improvement 2"]
}
"""

REFLECTION_PROMPT = """
You attempted this task and received the following feedback.
Original task: {task}
Your output: {output}
Evaluator feedback: {feedback}

Reflect on what went wrong and produce an improved output.
"""
```

---

## Multi-Agent Router

```python
ROUTER_PROMPT = """
Classify the user's request into exactly one category.
Categories: {categories}
Request: {request}
Output JSON: {{"category": "...", "confidence": 0-1}}
"""
```

Routing strategies:
- **LLM classification** (above) — flexible, handles edge cases
- **Embedding similarity** — fast, good for many categories
- **Keyword matching** — deterministic, use as fallback

---

## Agent Memory with ChromaDB

```python
import chromadb

client = chromadb.Client()
collection = client.get_or_create_collection("agent_memory")

# Store
collection.add(
    documents=[text],
    metadatas=[{"timestamp": ts, "agent": name}],
    ids=[doc_id]
)

# Retrieve
results = collection.query(query_texts=[query], n_results=5)
```

---

## Useful Frameworks Comparison

| Framework | Best For | Complexity |
|---|---|---|
| LangChain | Quick prototypes, lots of integrations | Medium |
| LangGraph | Stateful multi-agent graphs | High |
| AutoGen | Conversational multi-agent | Medium |
| CrewAI | Role-based agent teams | Low |
| Raw API | Full control, production | Low overhead |
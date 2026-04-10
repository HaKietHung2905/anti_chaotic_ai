"""
AI Agent Boilerplate Template
Replace TODOs with your implementation.
Pattern: ReAct (swap system prompt for other patterns)
"""
from __future__ import annotations
import json
import os
from typing import Any, Callable

import anthropic  # or: from openai import OpenAI

# ── Config ────────────────────────────────────────────────────────────────────
MODEL = "claude-sonnet-4-20250514"
MAX_ITERATIONS = 10
client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

# ── System Prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """
You are a helpful AI agent with access to tools.
Think step by step. Use tools when needed.
When you have enough information, give a Final Answer.
"""

# ── Tool Definitions ──────────────────────────────────────────────────────────
# Define tools in Anthropic tool format
TOOLS: list[dict] = [
    {
        "name": "example_tool",
        "description": "TODO: describe exactly what this tool does and when to use it.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The query to process"}
            },
            "required": ["query"],
        },
    },
    # Add more tools here
]

# ── Tool Implementations ──────────────────────────────────────────────────────
def example_tool(query: str) -> dict[str, Any]:
    """TODO: implement tool logic."""
    return {"status": "ok", "result": f"processed: {query}"}


TOOL_REGISTRY: dict[str, Callable] = {
    "example_tool": example_tool,
    # Register all tools here
}

# ── Agent Loop ────────────────────────────────────────────────────────────────
def run_agent(user_input: str) -> str:
    """Run the ReAct agent loop."""
    messages = [{"role": "user", "content": user_input}]

    for iteration in range(MAX_ITERATIONS):
        response = client.messages.create(
            model=MODEL,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        # Append assistant response to history
        messages.append({"role": "assistant", "content": response.content})

        # Check stop condition
        if response.stop_reason == "end_turn":
            # Extract text response
            for block in response.content:
                if hasattr(block, "text"):
                    return block.text
            return "No response generated."

        # Handle tool calls
        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_fn = TOOL_REGISTRY.get(block.name)
                    if tool_fn:
                        try:
                            result = tool_fn(**block.input)
                        except Exception as e:
                            result = {"status": "error", "error": str(e)}
                    else:
                        result = {"status": "error", "error": f"Unknown tool: {block.name}"}

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": json.dumps(result),
                    })

            messages.append({"role": "user", "content": tool_results})
            continue

        # Unexpected stop reason
        break

    return "Agent reached maximum iterations without a final answer."


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    query = input("Enter your query: ")
    answer = run_agent(query)
    print(f"\n{answer}")
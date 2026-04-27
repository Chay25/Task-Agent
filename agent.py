"""
The core agent loop.

The big idea:
  1. Send the user's task + tool descriptions to the LLM.
  2. LLM responds with either a final answer OR a request to use a tool.
  3. If a tool is requested, we run it and send the result back.
  4. Loop until the LLM gives a final answer (or we hit max_steps).
"""

import json
import os
import sys
from pathlib import Path
from typing import Callable, List, Optional

from dotenv import load_dotenv

sys.path.append(str(Path(__file__).resolve().parent))
from tools import (  # noqa: E402
    TOOL_SCHEMAS,
    get_openai_tool_schemas,
    run_tool,
)

load_dotenv()


SYSTEM_PROMPT = """You are TaskAgent, a helpful AI assistant that completes tasks for users.

You have access to several tools. When a user gives you a task:
1. Think about which tools you need to accomplish it.
2. Use tools one at a time, using earlier results to inform later decisions.
3. When you have enough information, give a clear, concise final answer.

Don't use tools unnecessarily — if you can answer directly, do so. But for math,
file operations, currency conversions, dates, or weather, always use the tools
rather than guessing.

Be concise. Don't narrate every step unless the user asks for details.
"""


# --------------------------------------------------------------------------
# Anthropic implementation
# --------------------------------------------------------------------------

def run_anthropic(
    task: str,
    max_steps: int = 10,
    on_step: Optional[Callable[[str], None]] = None,
) -> dict:
    """Run the agent loop using Anthropic's Claude."""
    from anthropic import Anthropic

    client = Anthropic()
    messages = [{"role": "user", "content": task}]
    trace = []

    for step in range(max_steps):
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOL_SCHEMAS,
            messages=messages,
        )

        # If the model is done (no tool calls), return the final text
        if response.stop_reason == "end_turn":
            text = "".join(
                b.text for b in response.content if getattr(b, "type", None) == "text"
            )
            trace.append({"step": step + 1, "type": "final", "content": text})
            return {"answer": text.strip(), "trace": trace, "steps": step + 1}

        # Otherwise, run any tool calls the model made
        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})
            tool_results = []

            for block in response.content:
                if getattr(block, "type", None) == "tool_use":
                    name = block.name
                    args = block.input
                    if on_step:
                        on_step(f"🔧 Step {step + 1}: Using {name}({json.dumps(args)})")
                    result = run_tool(name, args)
                    if on_step:
                        on_step(f"   ↳ {result[:150]}{'...' if len(result) > 150 else ''}")
                    trace.append({
                        "step": step + 1,
                        "type": "tool_use",
                        "tool": name,
                        "args": args,
                        "result": result,
                    })
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    })

            messages.append({"role": "user", "content": tool_results})
            continue

        # Unexpected stop reason
        return {
            "answer": f"(Stopped: {response.stop_reason})",
            "trace": trace,
            "steps": step + 1,
        }

    return {
        "answer": "Reached maximum step count without finishing the task.",
        "trace": trace,
        "steps": max_steps,
    }


# --------------------------------------------------------------------------
# OpenAI implementation
# --------------------------------------------------------------------------

def run_openai(
    task: str,
    max_steps: int = 10,
    on_step: Optional[Callable[[str], None]] = None,
) -> dict:
    """Run the agent loop using OpenAI's GPT."""
    from openai import OpenAI

    client = OpenAI()
    tools = get_openai_tool_schemas()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": task},
    ]
    trace = []

    for step in range(max_steps):
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=tools,
            max_tokens=1024,
        )
        msg = response.choices[0].message

        # If no tool calls, we're done
        if not msg.tool_calls:
            trace.append({"step": step + 1, "type": "final", "content": msg.content or ""})
            return {
                "answer": (msg.content or "").strip(),
                "trace": trace,
                "steps": step + 1,
            }

        # Otherwise, append assistant message and run each tool call
        messages.append(msg.model_dump())
        for tc in msg.tool_calls:
            name = tc.function.name
            try:
                args = json.loads(tc.function.arguments)
            except json.JSONDecodeError:
                args = {}
            if on_step:
                on_step(f"🔧 Step {step + 1}: Using {name}({json.dumps(args)})")
            result = run_tool(name, args)
            if on_step:
                on_step(f"   ↳ {result[:150]}{'...' if len(result) > 150 else ''}")
            trace.append({
                "step": step + 1,
                "type": "tool_use",
                "tool": name,
                "args": args,
                "result": result,
            })
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": result,
            })

    return {
        "answer": "Reached maximum step count without finishing the task.",
        "trace": trace,
        "steps": max_steps,
    }


# --------------------------------------------------------------------------
# Public entry point
# --------------------------------------------------------------------------

def run_agent(
    task: str,
    max_steps: int = 10,
    on_step: Optional[Callable[[str], None]] = None,
) -> dict:
    """
    Run the agent on a task.

    Returns a dict with:
      - answer: the final answer text
      - trace:  list of step records (tool calls and results)
      - steps:  number of steps taken
    """
    provider = os.getenv("LLM_PROVIDER", "anthropic").lower()

    if provider == "anthropic":
        if not os.getenv("ANTHROPIC_API_KEY"):
            return {
                "answer": "❌ ANTHROPIC_API_KEY not set. Add it to your .env file.",
                "trace": [],
                "steps": 0,
            }
        return run_anthropic(task, max_steps, on_step)

    if provider == "openai":
        if not os.getenv("OPENAI_API_KEY"):
            return {
                "answer": "❌ OPENAI_API_KEY not set. Add it to your .env file.",
                "trace": [],
                "steps": 0,
            }
        return run_openai(task, max_steps, on_step)

    return {
        "answer": f"❌ Unknown provider: {provider}. Use 'anthropic' or 'openai'.",
        "trace": [],
        "steps": 0,
    }

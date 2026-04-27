"""
Streamlit web app for TaskAgent.

Run with:
    streamlit run src/app.py
"""

import json
import sys
from pathlib import Path

import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent))
from agent import run_agent  # noqa: E402
from tools import TOOL_SCHEMAS  # noqa: E402


def main():
    st.set_page_config(page_title="TaskAgent", page_icon="🤖", layout="wide")

    st.title("🤖 TaskAgent")
    st.caption("An AI agent that uses tools to complete your tasks")

    # Sidebar — settings & info
    with st.sidebar:
        st.header("⚙️ Settings")
        max_steps = st.slider("Max steps", 1, 20, 10)
        st.markdown("---")
        st.subheader("🛠️ Available Tools")
        for tool in TOOL_SCHEMAS:
            with st.expander(f"`{tool['name']}`"):
                st.write(tool["description"])
        st.markdown("---")
        st.caption(
            "💡 Add your API key in `.env` and set `LLM_PROVIDER` to "
            "`anthropic` or `openai`."
        )

    # Example tasks
    st.subheader("Try an example task:")
    examples = [
        "Calculate 15% tip on $87.50, then convert to euros",
        "What time is it? How many days until New Year?",
        "Count the words in: 'AI agents are the future of automation'",
        "Write a haiku about Python to examples/python_haiku.txt",
        "Convert 1000 USD to EUR, GBP, JPY, and INR",
    ]
    cols = st.columns(len(examples))
    for i, example in enumerate(examples):
        with cols[i]:
            if st.button(example, key=f"ex_{i}", use_container_width=True):
                st.session_state.task_input = example

    # Main task input
    task = st.text_area(
        "📋 Your task:",
        value=st.session_state.get("task_input", ""),
        placeholder="e.g. Calculate compound interest on $5000 at 7% for 20 years",
        height=80,
        key="task_area",
    )

    if st.button("🚀 Run Agent", type="primary", use_container_width=True):
        if not task.strip():
            st.warning("Please enter a task first.")
            return

        # Container for live updates
        steps_container = st.container()
        steps_log = []

        def on_step(msg):
            steps_log.append(msg)
            with steps_container:
                with st.expander(f"🔧 Agent Steps ({len(steps_log)})", expanded=True):
                    for log in steps_log:
                        st.text(log)

        with st.spinner("Agent thinking..."):
            result = run_agent(task, max_steps=max_steps, on_step=on_step)

        # Final answer
        st.markdown("---")
        st.subheader(f"✅ Final Answer ({result['steps']} steps)")
        st.markdown(result["answer"])

        # Detailed trace
        with st.expander("🔍 Full Execution Trace"):
            for entry in result["trace"]:
                st.code(json.dumps(entry, indent=2, default=str), language="json")


if __name__ == "__main__":
    main()

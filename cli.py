"""
Command-line interface for TaskAgent.

Usage:
    python src/cli.py                          # interactive mode
    python src/cli.py "Calculate 15% of 200"   # single task
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from agent import run_agent  # noqa: E402


BANNER = r"""
 _____         _      _                    _
|_   _|_ _ ___| | __ / \   __ _  ___ _ __ | |_
  | |/ _` / __| |/ // _ \ / _` |/ _ \ '_ \| __|
  | | (_| \__ \   </ ___ \ (_| |  __/ | | | |_
  |_|\__,_|___/_|\_\_/   \_\__, |\___|_| |_|\__|
                            |___/
   AI Agent that completes tasks for you
"""


def print_step(message: str):
    """Callback to print agent steps as they happen."""
    print(f"  {message}")


def run_one_task(task: str):
    """Run a single task and print the result."""
    print(f"\n📋 Task: {task}\n")
    print("─" * 60)
    result = run_agent(task, on_step=print_step)
    print("─" * 60)
    print(f"\n✅ Final Answer ({result['steps']} step{'s' if result['steps'] != 1 else ''}):\n")
    print(result["answer"])
    print()


def interactive_mode():
    """Run the agent in interactive mode."""
    print(BANNER)
    print("Type a task and press Enter. Type 'quit' to exit.\n")

    while True:
        try:
            task = input("📋 Task > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Goodbye!")
            break

        if task.lower() in {"quit", "exit", "q"}:
            print("👋 Goodbye!")
            break
        if not task:
            continue

        run_one_task(task)


def main():
    if len(sys.argv) > 1:
        # Single-task mode
        task = " ".join(sys.argv[1:])
        run_one_task(task)
    else:
        # Interactive mode
        interactive_mode()


if __name__ == "__main__":
    main()

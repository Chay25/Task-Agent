"""
Tools that the agent can use to accomplish tasks.

Each tool has:
  - A function that does the actual work
  - A schema describing its inputs and what it does (so the LLM knows when to use it)

To add your own tool:
  1. Write the function
  2. Add a schema entry to TOOL_SCHEMAS
  3. Add the function to TOOL_FUNCTIONS
"""

import ast
import operator
import re
from datetime import datetime
from pathlib import Path

# Workspace where read_file/write_file operate (sandboxed for safety)
WORKSPACE = Path(__file__).resolve().parent.parent / "examples"
WORKSPACE.mkdir(exist_ok=True)


# --------------------------------------------------------------------------
# Tool implementations
# --------------------------------------------------------------------------

def calculator(expression: str) -> str:
    """Safely evaluate a math expression. Supports + - * / ** % and parentheses."""
    # Whitelist of allowed operations — never use eval() in production
    allowed_ops = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def _eval(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp):
            return allowed_ops[type(node.op)](_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp):
            return allowed_ops[type(node.op)](_eval(node.operand))
        raise ValueError(f"Unsupported expression: {ast.dump(node)}")

    try:
        tree = ast.parse(expression, mode="eval")
        result = _eval(tree.body)
        return f"{expression} = {result}"
    except Exception as e:
        return f"Error evaluating '{expression}': {e}"


def text_analyzer(text: str) -> str:
    """Analyze text — count words, characters, sentences."""
    chars = len(text)
    chars_no_space = len(text.replace(" ", ""))
    words = len(text.split())
    sentences = len(re.findall(r"[.!?]+", text)) or 1
    avg_word_len = chars_no_space / words if words else 0
    return (
        f"Characters: {chars} (without spaces: {chars_no_space})\n"
        f"Words: {words}\n"
        f"Sentences: {sentences}\n"
        f"Average word length: {avg_word_len:.1f}"
    )


def exchange_rate(from_currency: str, to_currency: str, amount: float) -> str:
    """Convert currency. Uses mock fixed rates — replace with a real API in production."""
    # Mock rates relative to USD
    rates_to_usd = {
        "USD": 1.0,
        "EUR": 1.09,    # 1 EUR = 1.09 USD
        "GBP": 1.27,
        "JPY": 0.0067,
        "INR": 0.012,
        "CAD": 0.74,
        "AUD": 0.66,
    }
    fc = from_currency.upper()
    tc = to_currency.upper()
    if fc not in rates_to_usd or tc not in rates_to_usd:
        supported = ", ".join(rates_to_usd)
        return f"Unsupported currency. Supported: {supported}"
    in_usd = amount * rates_to_usd[fc]
    converted = in_usd / rates_to_usd[tc]
    return f"{amount} {fc} = {converted:.2f} {tc} (mock rate)"


def current_datetime() -> str:
    """Return the current date and time."""
    now = datetime.now()
    return now.strftime("%A, %B %d, %Y at %I:%M %p")


def weather(city: str) -> str:
    """Return weather for a city. Mock data — replace with a real API in production."""
    # Deterministic mock based on city name length, just for demo
    conditions = ["sunny", "partly cloudy", "cloudy", "light rain", "windy"]
    temps = [62, 68, 71, 74, 78, 82]
    cond = conditions[len(city) % len(conditions)]
    temp = temps[len(city) % len(temps)]
    return f"{city}: {temp}°F, {cond} (mock data)"


def read_file(filename: str) -> str:
    """Read a text file from the workspace folder."""
    path = WORKSPACE / Path(filename).name  # strip directories for safety
    if not path.exists():
        files = [f.name for f in WORKSPACE.iterdir() if f.is_file()]
        return f"File '{filename}' not found. Available files: {files or '(none)'}"
    try:
        return path.read_text(encoding="utf-8")
    except Exception as e:
        return f"Error reading file: {e}"


def write_file(filename: str, content: str) -> str:
    """Write content to a text file in the workspace folder."""
    path = WORKSPACE / Path(filename).name
    try:
        path.write_text(content, encoding="utf-8")
        return f"Successfully wrote {len(content)} characters to {path.name}"
    except Exception as e:
        return f"Error writing file: {e}"


# --------------------------------------------------------------------------
# Tool registry — the LLM sees these schemas and knows when to use each tool
# --------------------------------------------------------------------------

TOOL_FUNCTIONS = {
    "calculator": calculator,
    "text_analyzer": text_analyzer,
    "exchange_rate": exchange_rate,
    "current_datetime": current_datetime,
    "weather": weather,
    "read_file": read_file,
    "write_file": write_file,
}


# Anthropic-style tool schemas. We convert to OpenAI format in agent.py if needed.
TOOL_SCHEMAS = [
    {
        "name": "calculator",
        "description": "Safely evaluate a math expression. Supports +, -, *, /, **, %, parentheses.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Math expression like '15 * 8 + 3' or '100 / (4 + 1)'",
                }
            },
            "required": ["expression"],
        },
    },
    {
        "name": "text_analyzer",
        "description": "Analyze a piece of text — counts words, characters, and sentences.",
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "The text to analyze"},
            },
            "required": ["text"],
        },
    },
    {
        "name": "exchange_rate",
        "description": "Convert an amount from one currency to another. Use for any currency conversion question.",
        "input_schema": {
            "type": "object",
            "properties": {
                "from_currency": {
                    "type": "string",
                    "description": "Source currency code (USD, EUR, GBP, JPY, INR, CAD, AUD)",
                },
                "to_currency": {
                    "type": "string",
                    "description": "Target currency code (USD, EUR, GBP, JPY, INR, CAD, AUD)",
                },
                "amount": {"type": "number", "description": "Amount to convert"},
            },
            "required": ["from_currency", "to_currency", "amount"],
        },
    },
    {
        "name": "current_datetime",
        "description": "Get the current date and time. Use whenever the user asks 'what time is it' or 'what's today's date'.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "weather",
        "description": "Get the current weather for a city. Returns temperature and conditions.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name"},
            },
            "required": ["city"],
        },
    },
    {
        "name": "read_file",
        "description": "Read the contents of a text file from the workspace folder.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filename": {"type": "string", "description": "Filename (e.g. 'notes.txt')"},
            },
            "required": ["filename"],
        },
    },
    {
        "name": "write_file",
        "description": "Write text content to a file in the workspace folder. Overwrites existing files.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filename": {"type": "string", "description": "Filename to write to"},
                "content": {"type": "string", "description": "Content to write"},
            },
            "required": ["filename", "content"],
        },
    },
]


def run_tool(name: str, arguments: dict) -> str:
    """Execute a tool by name with the given arguments. Returns the result as a string."""
    if name not in TOOL_FUNCTIONS:
        return f"Unknown tool: {name}"
    try:
        func = TOOL_FUNCTIONS[name]
        result = func(**arguments)
        return str(result)
    except TypeError as e:
        return f"Bad arguments for {name}: {e}"
    except Exception as e:
        return f"Error running {name}: {e}"


def get_openai_tool_schemas():
    """Convert Anthropic-style schemas to OpenAI format."""
    out = []
    for t in TOOL_SCHEMAS:
        out.append({
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t["description"],
                "parameters": t["input_schema"],
            },
        })
    return out

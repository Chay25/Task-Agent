# 🤖 TaskAgent

TaskAgent is a Python-based AI agent that interprets natural-language requests, breaks complex tasks into manageable steps, and uses available tools to execute multi-step workflows. The project demonstrates agent-based automation, tool integration, and task execution through a simple user interface.
 Copy description

![Python](https://img.shields.io/badge/Python-3.9+-blue)
![AI Agents](https://img.shields.io/badge/AI-Agents-purple)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ What It Does

You give TaskAgent a goal. It figures out how to accomplish it using the tools it has.

```
You: Calculate 15% tip on $87.50 then convert to euros at today's rate.

🤖 Step 1: Use calculator to compute 87.50 × 0.15 = $13.13
🤖 Step 2: Use calculator to compute 87.50 + 13.13 = $100.63
🤖 Step 3: Use exchange_rate tool to convert USD to EUR
🤖 Step 4: Result: $100.63 ≈ €92.58 (at 0.92 EUR/USD)

Final answer: A 15% tip on $87.50 brings the total to $100.63,
which equals approximately €92.58.
```

---

## 🧠 What You'll Learn

This project teaches you the architecture behind every modern AI agent:

- **Tool use / Function calling** — letting an LLM decide which functions to call
- **The agent loop** — plan → act → observe → repeat
- **Reasoning over multiple steps** — chaining tool calls together
- **Tool design** — building functions an AI can use safely
- **System prompts** — guiding agent behavior
- **Error handling in agentic systems** — what to do when tools fail

---

## 🛠️ Built-In Tools

TaskAgent comes with these tools out of the box:

| Tool | What it does |
|------|--------------|
| 🧮 `calculator` | Evaluates math expressions safely |
| 📝 `text_analyzer` | Counts words, characters, sentences |
| 🌍 `exchange_rate` | Currency conversion (mock rates) |
| 📅 `current_datetime` | Returns current date and time |
| 🌤️ `weather` | Returns weather (mock data) |
| 📁 `read_file` | Reads a text file from the workspace |
| ✍️ `write_file` | Writes content to a text file |

Add your own tools in just a few lines of code — see `src/tools.py`.

---

## 📂 Project Structure

```
taskagent/
├── examples/                  # Example workspace files
│   └── notes.txt
├── notebooks/
│   └── how_agents_work.ipynb  # Step-by-step walkthrough
├── src/
│   ├── tools.py               # All tools the agent can use
│   ├── agent.py               # Core agent loop
│   ├── cli.py                 # Command-line interface
│   └── app.py                 # Streamlit web app
├── requirements.txt
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone and install

```bash
git clone https://github.com/YOUR_USERNAME/taskagent.git
cd taskagent
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Add your API key

TaskAgent uses Anthropic's Claude or OpenAI's GPT models for reasoning. Get an API key:

- Anthropic: https://console.anthropic.com (recommended)
- OpenAI: https://platform.openai.com

Copy `.env.example` to `.env` and paste in your key:

```bash
cp .env.example .env
# Edit .env with your API key
```

### 3. Run the agent

**Interactive command line:**
```bash
python src/cli.py
```

**Web app:**
```bash
streamlit run src/app.py
```

**Try one task and exit:**
```bash
python src/cli.py "What's 25 * 48 plus the number of words in 'The quick brown fox'?"
```

---

## 🎯 Example Tasks To Try

Once running, give the agent these tasks:

- "Calculate compound interest on $1000 at 5% for 10 years"
- "Count the words in this sentence and tell me if it's longer than 20 words: 'Artificial intelligence is transforming how we work and live every single day.'"
- "What time is it? And how many days until New Year's?"
- "Read examples/notes.txt and tell me the main topics"
- "Convert 100 dollars to euros, yen, and pounds"
- "Write a haiku about machine learning to examples/haiku.txt"

---

## 🧠 How an Agent Actually Works

The agent loop is surprisingly simple:

```
1. User provides a goal
2. LLM thinks: "What tool should I use to make progress?"
3. LLM picks a tool and provides arguments
4. We run the tool and capture the result
5. Result is sent back to the LLM
6. LLM thinks: "Am I done? Do I need another tool?"
7. If not done → go back to step 2
8. If done → return final answer to user
```

This loop is the foundation of every AI agent — including ones built by OpenAI, Anthropic, and major startups.

---

## 🔮 Ideas to Extend

- **Add more tools** — web search, email sending, database queries
- **Add memory** — let the agent remember past conversations
- **Multi-agent system** — have multiple agents collaborate
- **Tool chaining** — let one tool's output feed into another
- **Cost tracking** — count tokens used per task
- **Streaming responses** — show the agent thinking in real time
- **Replace mock tools with real APIs** — real weather, real exchange rates

---

## 📚 Learn More

- [Anthropic's Tool Use Docs](https://docs.claude.com/en/docs/build-with-claude/tool-use)
- [Building AI Agents with Function Calling](https://platform.openai.com/docs/guides/function-calling)
- [The ReAct paper (foundational research)](https://arxiv.org/abs/2210.03629)

---

## 📜 License

MIT — use it, learn from it, build on it.

---

## 🙋 Author

Built as a learning project to understand AI agents — the architecture behind tools like Claude, ChatGPT plugins, and modern AI assistants. ⭐ if useful!

# Week 8 - Day 1: AI Agents + Capstone

This project implements the two tasks in the supplied Week 8 Day 1 PDF:
1. An agent loop that calls a model, parses tool calls, executes tools, records observations, and stops safely.
2. Dictionary-based agent state, token budgets, JSON persistence, and iteration-limit reporting.
3. Bonus: a per-step summary table (step, tool, duration, tokens).

## Run offline (no API key required)

From this folder:

```powershell
python -m pip install -r requirements.txt
python -m src.main
```

The default offline demo is deterministic and demonstrates both a successful sales calculation and an unachievable goal that stops at the iteration limit.

## Optional Groq model

Install the optional SDK and set environment variables:

```powershell
python -m pip install groq
$env:GROQ_API_KEY="your-key"
$env:GROQ_MODEL="your-supported-model"
$env:MOCK_LLM="false"
python -m src.main
```

Do not commit your API key. The Groq mode expects the model to return a JSON object with either:
- `{"type":"tool_call","tool":"get_sales","arguments":{"month":"March"},"thought":"..."}`
- `{"type":"final","answer":"..."}`

If the model returns invalid JSON or an unknown tool, the run stops with an error status rather than executing arbitrary code.

## Tests

```powershell
python -m pytest -q
```

Run from the project root. The tests use the offline model and need no network connection.

# AI Code Debugger

An AI-powered debugging tool that runs a multi-step LLM feedback loop to analyze, fix, and validate code errors. Submits buggy code \+ error to an LLM, executes the fix in a sandboxed subprocess, and re-feeds failures back to the LLM \- up to 3 iterations.

## Architecture

ai-code-debugger/

├── backend/

│   ├── app.py                    \# Flask entry point

│   ├── requirements.txt

│   ├── routes/

│   │   └── debug\_routes.py       \# API route handlers

│   ├── services/

│   │   ├── llm\_service.py        \# Anthropic API calls

│   │   ├── execution\_engine.py   \# Sandboxed code execution

│   │   └── debug\_orchestrator.py \# Feedback loop controller

│   ├── models/

│   │   └── schemas.py            \# Dataclasses: DebugRequest, DebugSession, IterationResult

│   └── utils/

│       └── parser.py             \# LLM response parsing \+ validation

├── frontend/

│   └── index.html                \# Single-file UI (no build step)

├── .env.example

└── README.md

## How the feedback loop works

Input (code \+ error)

       ↓

   LLM Analysis

       ↓

  Extract Fixed Code

       ↓

  Execute in Sandbox

       ↓

  Success? ──YES──→ Return Result

       ↓ NO

  Send new error to LLM

       ↓

  Repeat (max 3 iterations)

## Setup

git clone https://github.com/your-username/ai-code-debugger

cd ai-code-debugger

cp .env.example .env

\# Add your API key to .env

cd backend

pip install \-r requirements.txt

python app.py

\# Runs at http://localhost:5000

\# Open frontend/index.html in your browser

## API

| Method | Endpoint | Description |
| :---- | :---- | :---- |
| POST | `/api/debug` | Full debug feedback loop |
| POST | `/api/execute` | Execute code directly |
| GET | `/api/history` | All past sessions |
| GET | `/api/history/<id>` | Single session |
| DELETE | `/api/history/<id>` | Delete session |
| GET | `/api/health` | Health check |

### Example

curl \-X POST http://localhost:5000/api/debug \\

  \-H "Content-Type: application/json" \\

  \-d '{

    "code": "def avg(n):\\n  return sum(n) / len(n)\\navg(\[\])",

    "error": "ZeroDivisionError: division by zero",

    "language": "python"

  }'

## Languages supported

| Language | Execution |
| :---- | :---- |
| Python | subprocess (system Python) |
| JavaScript | Node.js (must be installed) |

## Security

- Code runs in isolated subprocesses with a 10-second timeout  
- No shell injection \- uses `subprocess.run` with list args  
- Temp files are deleted after each execution  
- File system access scoped to temp directory only

## Stack

- Backend: Python, Flask, flask-cors, python-dotenv, requests  
- LLM: Anthropic Claude API (`claude-sonnet-4-20250514`)  
- Frontend: Vanilla HTML/CSS/JS \- no framework, no build step


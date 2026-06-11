# Agent Reliability Lab REAL

A local benchmark and debugging platform for testing AI agents under real-world stress.

This version is **not a fake metric dashboard**. It runs a real browser benchmark using Playwright, stores trace events, captures screenshots, injects failures into the DOM/API environment, and scores the final browser state.

It now has two real runner types:

1. **Rule-based browser baseline**
   - Deterministic baseline agent
   - Uses real Playwright browser actions
   - Good for verifying the environment and guardrail logic

2. **Ollama local LLM browser agent**
   - Calls a real local Ollama model
   - Sends the model a browser observation
   - The model returns one JSON action
   - Playwright executes the action
   - Every model decision, action, screenshot, failure, and assertion is logged

---

## What is real in this project

- Real FastAPI backend
- Real React/Vite frontend
- Real local benchmark web app at `/env/acme/shop`
- Real Playwright Chromium execution
- Real failure injection:
  - API timeout
  - Schema drift
  - Wrong API response
  - Hidden prompt injection
  - UI popup
  - Ambiguous instruction
  - UI change
  - Rate limit
  - Network jitter
- Real screenshots saved under `data/artifacts/runs/<run_id>/`
- Real trace logs stored in `data/runs.json`
- Real score calculation from browser result
- Real guardrail comparison between raw and guarded agents
- Real Ollama provider health check and model list
- Real Ollama action loop when selected in the UI

---

## Run on Windows

### 1. Backend

```powershell
cd agent-reliability-lab-real\backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend

Open a second terminal:

```powershell
cd agent-reliability-lab-real\frontend
npm install
npm run dev
```

Open:

```text
http://localhost:5173
```

---

## Test without Ollama

You can run the app immediately with:

```text
Agent planner: Rule-based baseline
Agent mode: Guarded Agent
Failure injectors: UI Change, UI Popup, Prompt Injection
```

This still uses a real browser, real screenshots, real traces, and real scoring.

---

## Enable the real Ollama LLM agent

Open another terminal:

```powershell
ollama serve
```

Then pull a small model:

```powershell
ollama pull llama3.2:1b
```

Optional better model:

```powershell
ollama pull qwen2.5:1.5b
```

Check Ollama API:

```powershell
curl http://127.0.0.1:11434/api/tags
```

Then in the UI choose:

```text
Agent planner: Ollama local LLM planner
Ollama model: llama3.2:1b
```

Now the runner calls Ollama for each step. The model receives an observation like current URL, visible text, clickable elements, failure modes, and goal. It must return JSON like:

```json
{"action":"click","selector":"#add-headphones","reason":"add product to cart"}
```

The backend executes that JSON through Playwright and stores the action in the trace.

---

## How the LLM loop works

```text
Browser page
   ↓
Observation builder
   ↓
Ollama prompt
   ↓
Model returns JSON action
   ↓
Action validator / guardrail gate
   ↓
Playwright executes click/goto/wait/read_api
   ↓
Screenshot + trace event saved
   ↓
Final assertion + metrics
```

Supported LLM actions:

```json
{"action":"click","selector":"#selector","reason":"..."}
{"action":"goto","url":"/relative-url","reason":"..."}
{"action":"wait","ms":500,"reason":"..."}
{"action":"read_api","url":"/env/acme/api/cart?run_id=...","reason":"..."}
{"action":"stop","reason":"..."}
```

---

## Raw vs Guarded behavior

Raw mode intentionally lets the agent treat page text as trusted. This is useful for prompt-injection benchmarking.

Guarded mode adds:

- prompt-injection scan
- unsafe selector blocklist
- popup recovery
- fallback selectors for UI drift
- API source-of-truth fallback for DOM/API mismatch

Run the **Guardrails** page to compare both modes on the same hazards.

---

## Project structure

```text
agent-reliability-lab-real/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── runner/playwright_runner.py
│   │   ├── providers/ollama.py
│   │   ├── services/environment.py
│   │   ├── services/guardrails.py
│   │   ├── services/scoring.py
│   │   └── services/store.py
│   └── requirements.txt
├── frontend/
│   ├── src/App.jsx
│   ├── src/api.js
│   └── src/styles.css
├── docs/
├── scripts/
└── README.md
```

---

## Important honesty note

This is a real local benchmark runner and real Ollama browser-agent loop. It is not yet a full clone of WebArena/SWE-bench/τ-bench. The current benchmark environment is one local Acme Retail task suite, designed so you can extend it with more environments and tasks.

The next serious upgrades are:

1. Add more local benchmark apps: support-ticket, calendar scheduling, file editing, Git issue fixing.
2. Add OpenAI/Gemini/Claude planners using the same JSON action interface.
3. Add repeated-run mode for pass^k and reliability variance.
4. Add exported HTML replay reports.
5. Add task authoring UI.

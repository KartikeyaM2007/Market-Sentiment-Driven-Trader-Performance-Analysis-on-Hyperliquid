# Windows Run Guide

Backend:

```powershell
cd agent-reliability-lab-real\backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
uvicorn app.main:app --reload --port 8000
```

Frontend:

```powershell
cd agent-reliability-lab-real\frontend
npm install
npm run dev
```

Ollama optional but required for LLM-planner mode:

```powershell
ollama serve
ollama pull llama3.2:1b
```

Open:

```text
http://localhost:5173
```

If a run fails with missing browser executable, run:

```powershell
python -m playwright install chromium
```

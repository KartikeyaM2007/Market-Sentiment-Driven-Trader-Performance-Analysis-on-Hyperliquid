# Architecture

```text
React UI
  ↓
FastAPI backend
  ↓
Run store + artifact store
  ↓
Playwright browser runner
  ↓
Local benchmark environment
```

For Ollama mode:

```text
Playwright page
  ↓
Observation builder
  ↓
OllamaProvider.plan_next_action()
  ↓
JSON action
  ↓
Guardrail gate
  ↓
Playwright execution
  ↓
Trace event + screenshot
```

The system is designed as a benchmark/debugger, not just a chatbot. The core artifact is the trace.

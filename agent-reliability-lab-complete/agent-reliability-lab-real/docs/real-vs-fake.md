# Real vs Fake Boundary

This project now separates three things clearly.

## Real

- FastAPI backend serves the benchmark app and API.
- Playwright launches Chromium and executes browser actions.
- Screenshots are captured from the real browser.
- Failures mutate the actual local app/API behavior.
- Trace events are persisted to `data/runs.json`.
- Metrics are computed from final state and trace events.
- Ollama mode calls a real local model to choose actions.

## Still small / MVP

- The project currently ships one benchmark app: Acme Retail checkout.
- The LLM planner uses a JSON action protocol, not a full autonomous browser framework.
- The benchmark is local, not a scrape of production websites.

## Not faked

- The run table does not invent metrics.
- The screenshot replay is not generated UI art.
- The Ollama planner is not a placeholder. If selected, the backend calls `/api/generate` on your local Ollama server and logs the model response.

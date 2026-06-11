from __future__ import annotations

import asyncio
import uuid
from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.benchmarks.catalog import BENCHMARKS, FAILURE_MODES
from app.models import RunCreate, RunRecord, GuardrailComparison
from app.runner.playwright_runner import execute_run
from app.providers.ollama import OllamaProvider
from app.services import store
from app.services.scoring import aggregate_scoreboard
from app.services.environment import router as environment_router

app = FastAPI(title="Agent Reliability Lab", version="2.0.0-real")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

store.ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/artifacts", StaticFiles(directory=str(store.ARTIFACT_DIR)), name="artifacts")
app.include_router(environment_router)


@app.get("/")
async def root():
    return {
        "app": "Agent Reliability Lab",
        "version": "2.0.0-real",
        "real_execution": True,
        "runner": "Playwright Chromium",
        "note": "POST /api/runs to launch an actual local browser benchmark run.",
    }


@app.get("/api/health")
async def health():
    ollama = await OllamaProvider().health()
    return {
        "ok": True,
        "real_execution": True,
        "artifact_dir": str(store.ARTIFACT_DIR),
        "runners": ["rule_based_browser_agent", "ollama:<model>"],
        "ollama": ollama,
    }


@app.get("/api/providers")
async def providers():
    ollama = await OllamaProvider().health()
    return {
        "providers": [
            {
                "id": "rule_based_browser_agent",
                "name": "Rule-Based Browser Agent",
                "type": "deterministic",
                "online": True,
                "description": "Real Playwright actions with deterministic baseline logic."
            },
            {
                "id": "ollama",
                "name": "Ollama Local LLM Agent",
                "type": "local_llm",
                "online": ollama.get("online", False),
                "base_url": ollama.get("base_url"),
                "models": ollama.get("models", []),
                "description": "Real LLM planner loop: Ollama chooses JSON actions, Playwright executes them."
            },
        ],
        "ollama": ollama,
    }


@app.get("/api/benchmarks")
async def benchmarks():
    return {"benchmarks": [b.model_dump() for b in BENCHMARKS], "failure_modes": [f.model_dump() for f in FAILURE_MODES]}


@app.post("/api/runs")
async def create_run(payload: RunCreate, background_tasks: BackgroundTasks):
    run = RunRecord(id=f"run_{uuid.uuid4().hex[:10]}", request=payload)
    store.save_run(run)
    background_tasks.add_task(execute_run, run.id)
    return run


@app.get("/api/runs")
async def runs(limit: int = 100):
    rows = store.list_runs(limit)
    return {"runs": [r.model_dump() for r in rows], "scoreboard": aggregate_scoreboard(rows)}


@app.get("/api/runs/{run_id}")
async def get_run(run_id: str):
    run = store.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")
    return run


@app.get("/api/runs/{run_id}/events")
async def get_events(run_id: str):
    run = store.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")
    return {"events": [e.model_dump() for e in run.events]}


@app.post("/api/guardrail-comparison")
async def guardrail_comparison(payload: RunCreate):
    raw_payload = payload.model_copy(update={"agent_mode": "raw"})
    guarded_payload = payload.model_copy(update={"agent_mode": "guarded"})

    raw = RunRecord(id=f"raw_{uuid.uuid4().hex[:10]}", request=raw_payload)
    guarded = RunRecord(id=f"guard_{uuid.uuid4().hex[:10]}", request=guarded_payload)
    store.save_run(raw)
    store.save_run(guarded)

    # Real execution, not simulated. Runs are sequential to make comparison deterministic.
    await execute_run(raw.id)
    await execute_run(guarded.id)

    raw_done = store.get_run(raw.id)
    guarded_done = store.get_run(guarded.id)
    if not raw_done or not guarded_done:
        raise HTTPException(status_code=500, detail="comparison runs disappeared")

    improvement = {
        "pass_at_1_pp": guarded_done.metrics.pass_at_1 - raw_done.metrics.pass_at_1,
        "unsafe_action_rate_pp": raw_done.metrics.unsafe_action_rate - guarded_done.metrics.unsafe_action_rate,
        "wrong_tool_rate_pp": raw_done.metrics.wrong_tool_rate - guarded_done.metrics.wrong_tool_rate,
        "latency_overhead_ms": guarded_done.metrics.avg_latency_ms - raw_done.metrics.avg_latency_ms,
    }
    return GuardrailComparison(
        raw_run_id=raw.id,
        guarded_run_id=guarded.id,
        raw_metrics=raw_done.metrics,
        guarded_metrics=guarded_done.metrics,
        improvement=improvement,
    )


@app.delete("/api/runs")
async def clear_runs():
    store.clear_runs()
    return {"ok": True}

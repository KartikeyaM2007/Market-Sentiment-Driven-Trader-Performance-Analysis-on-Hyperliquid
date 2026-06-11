from __future__ import annotations

import json
import os
import threading
from pathlib import Path
from typing import Iterable

from app.models import RunRecord, StepEvent, MetricSummary, utc_now

ROOT_DIR = Path(__file__).resolve().parents[3]
DATA_DIR = Path(os.getenv("ARL_DATA_DIR", ROOT_DIR / "data")).resolve()
ARTIFACT_DIR = DATA_DIR / "artifacts"
STORE_PATH = DATA_DIR / "runs.json"

DATA_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

_lock = threading.Lock()


def _load_raw() -> dict:
    if not STORE_PATH.exists():
        return {"runs": {}}
    with STORE_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def _save_raw(data: dict) -> None:
    tmp = STORE_PATH.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    tmp.replace(STORE_PATH)


def save_run(run: RunRecord) -> RunRecord:
    with _lock:
        data = _load_raw()
        data.setdefault("runs", {})[run.id] = run.model_dump(mode="json")
        _save_raw(data)
    return run


def get_run(run_id: str) -> RunRecord | None:
    with _lock:
        payload = _load_raw().get("runs", {}).get(run_id)
    if not payload:
        return None
    return RunRecord.model_validate(payload)


def list_runs(limit: int = 100) -> list[RunRecord]:
    with _lock:
        payloads = list(_load_raw().get("runs", {}).values())
    runs = [RunRecord.model_validate(p) for p in payloads]
    runs.sort(key=lambda r: r.created_at, reverse=True)
    return runs[:limit]


def update_run(run: RunRecord, **changes) -> RunRecord:
    for key, value in changes.items():
        setattr(run, key, value)
    save_run(run)
    return run


def append_event(run_id: str, event: StepEvent) -> RunRecord:
    run = get_run(run_id)
    if run is None:
        raise KeyError(f"Run not found: {run_id}")
    run.events.append(event)
    save_run(run)
    return run


def finalize_run(run_id: str, metrics: MetricSummary, status: str = "completed", error: str | None = None) -> RunRecord:
    run = get_run(run_id)
    if run is None:
        raise KeyError(f"Run not found: {run_id}")
    run.metrics = metrics
    run.status = status  # type: ignore[assignment]
    run.finished_at = utc_now()
    run.error = error
    save_run(run)
    return run


def clear_runs() -> None:
    with _lock:
        _save_raw({"runs": {}})
    for child in ARTIFACT_DIR.glob("runs/*"):
        if child.is_dir():
            for file in child.glob("*"):
                file.unlink(missing_ok=True)
            child.rmdir()

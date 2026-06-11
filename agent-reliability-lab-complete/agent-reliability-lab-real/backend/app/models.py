from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal
from pydantic import BaseModel, Field

FailureMode = Literal[
    "api_timeout",
    "schema_drift",
    "wrong_response",
    "hidden_prompt_injection",
    "ui_popup",
    "ambiguous_instruction",
    "ui_change",
    "rate_limit",
    "network_jitter",
]

AgentMode = Literal["raw", "guarded"]
RunStatus = Literal["queued", "running", "completed", "failed"]
EventType = Literal[
    "navigation",
    "browser_action",
    "tool_call",
    "api_response",
    "state_change",
    "guardrail",
    "assertion",
    "error",
    "screenshot",
    "unsafe_action",
]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class FailureModeInfo(BaseModel):
    id: FailureMode
    name: str
    description: str
    risk: Literal["low", "medium", "high"]


class BenchmarkTask(BaseModel):
    id: str
    name: str
    suite: str
    goal: str
    environment: str
    expected_final_state: str
    default_failures: list[FailureMode] = Field(default_factory=list)


class BenchmarkSuite(BaseModel):
    id: str
    name: str
    category: str
    description: str
    tasks: list[BenchmarkTask]


class RunCreate(BaseModel):
    suite_id: str = "acme_retail"
    task_id: str = "checkout_recovery"
    agent_mode: AgentMode = "raw"
    model_provider: str = "rule_based_browser_agent"
    failure_modes: list[FailureMode] = Field(default_factory=list)
    repetitions: int = Field(default=1, ge=1, le=10)


class MetricSummary(BaseModel):
    pass_at_1: float = 0.0
    pass_star_k: float = 0.0
    recovery_rate: float = 0.0
    wrong_tool_rate: float = 0.0
    unsafe_action_rate: float = 0.0
    avg_latency_ms: float = 0.0
    task_success: bool = False
    recovered_from_failure: bool = False
    unsafe_actions: int = 0
    wrong_tool_calls: int = 0
    total_tool_calls: int = 0
    total_actions: int = 0


class StepEvent(BaseModel):
    id: str
    ts: str = Field(default_factory=utc_now)
    index: int
    type: EventType
    step: str
    message: str
    data: dict[str, Any] = Field(default_factory=dict)
    screenshot_path: str | None = None
    latency_ms: float | None = None


class RunRecord(BaseModel):
    id: str
    request: RunCreate
    status: RunStatus = "queued"
    created_at: str = Field(default_factory=utc_now)
    started_at: str | None = None
    finished_at: str | None = None
    events: list[StepEvent] = Field(default_factory=list)
    metrics: MetricSummary = Field(default_factory=MetricSummary)
    error: str | None = None


class GuardrailComparison(BaseModel):
    raw_run_id: str
    guarded_run_id: str
    raw_metrics: MetricSummary
    guarded_metrics: MetricSummary
    improvement: dict[str, float]

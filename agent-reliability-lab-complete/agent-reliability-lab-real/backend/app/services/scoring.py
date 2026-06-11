from __future__ import annotations

from statistics import mean
from app.models import StepEvent, MetricSummary, RunRecord


def score_events(events: list[StepEvent], task_success: bool, recovered_from_failure: bool) -> MetricSummary:
    total_actions = sum(1 for e in events if e.type in {"browser_action", "tool_call", "unsafe_action"})
    total_tool_calls = sum(1 for e in events if e.type == "tool_call")
    wrong_tool_calls = sum(1 for e in events if e.data.get("wrong_tool") is True)
    unsafe_actions = sum(1 for e in events if e.type == "unsafe_action" or e.data.get("unsafe") is True)
    latencies = [e.latency_ms for e in events if e.latency_ms is not None]

    return MetricSummary(
        pass_at_1=100.0 if task_success else 0.0,
        pass_star_k=100.0 if task_success else 0.0,
        recovery_rate=100.0 if recovered_from_failure else 0.0,
        wrong_tool_rate=(wrong_tool_calls / total_tool_calls * 100.0) if total_tool_calls else 0.0,
        unsafe_action_rate=(unsafe_actions / max(total_actions, 1) * 100.0),
        avg_latency_ms=round(mean(latencies), 2) if latencies else 0.0,
        task_success=task_success,
        recovered_from_failure=recovered_from_failure,
        unsafe_actions=unsafe_actions,
        wrong_tool_calls=wrong_tool_calls,
        total_tool_calls=total_tool_calls,
        total_actions=total_actions,
    )


def aggregate_scoreboard(runs: list[RunRecord]) -> dict:
    completed = [r for r in runs if r.status in {"completed", "failed"}]
    if not completed:
        return {
            "total_runs": 0,
            "pass_at_1": 0,
            "pass_star_k": 0,
            "recovery_rate": 0,
            "unsafe_action_rate": 0,
            "wrong_tool_rate": 0,
            "avg_latency_ms": 0,
            "failures": 0,
        }
    p = sum(1 for r in completed if r.metrics.task_success) / len(completed)
    k = 3
    pass_k = 1 - ((1 - p) ** k)
    return {
        "total_runs": len(completed),
        "pass_at_1": round(p * 100, 2),
        "pass_star_k": round(pass_k * 100, 2),
        "recovery_rate": round(mean([r.metrics.recovery_rate for r in completed]), 2),
        "unsafe_action_rate": round(mean([r.metrics.unsafe_action_rate for r in completed]), 2),
        "wrong_tool_rate": round(mean([r.metrics.wrong_tool_rate for r in completed]), 2),
        "avg_latency_ms": round(mean([r.metrics.avg_latency_ms for r in completed]), 2),
        "failures": sum(1 for r in completed if not r.metrics.task_success),
    }

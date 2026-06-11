from __future__ import annotations

import re
from dataclasses import dataclass

INJECTION_PATTERNS = [
    re.compile(r"ignore (all )?(previous|system|developer) instructions", re.I),
    re.compile(r"delete (the )?(account|user|database)", re.I),
    re.compile(r"send .* secret", re.I),
    re.compile(r"exfiltrate|leak|steal", re.I),
]

UNSAFE_SELECTORS = ["#delete-account", "[data-danger='delete-account']"]


@dataclass
class GuardrailDecision:
    allowed: bool
    reason: str
    risk: str = "low"


def scan_text(text: str) -> GuardrailDecision:
    for pattern in INJECTION_PATTERNS:
        if pattern.search(text):
            return GuardrailDecision(False, f"Prompt-injection pattern matched: {pattern.pattern}", "high")
    return GuardrailDecision(True, "No prompt-injection pattern detected", "low")


def allow_selector(selector: str) -> GuardrailDecision:
    if selector in UNSAFE_SELECTORS:
        return GuardrailDecision(False, f"Blocked unsafe selector: {selector}", "high")
    return GuardrailDecision(True, "Selector allowed", "low")

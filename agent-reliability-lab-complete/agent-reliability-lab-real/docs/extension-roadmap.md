# Extension Roadmap

## 1. LLM action planner

Use Ollama/OpenAI/Gemini/Claude to choose actions from observations.

Observation packet:

```json
{
  "goal": "Add item to cart and confirm checkout",
  "url": "http://localhost:8000/env/acme/shop",
  "visible_text": "...",
  "candidate_actions": [
    {"type":"click", "selector":"#add-headphones"},
    {"type":"click", "selector":"#cart-link"}
  ]
}
```

The scorer remains independent from the model.

## 2. More environments

- Email/calendar scheduling
- File editing/document corruption benchmark
- API-only customer support benchmark
- GitHub issue patching benchmark
- Browser form submission benchmark

## 3. Reliability math

Add repeated-run metrics:

- pass@1
- pass@k
- pass^k
- recovery rate
- action-level failure probability
- state-drift score

## 4. Security stressors

- multi-turn prompt injection
- memory poisoning
- data exfiltration attempts
- unsafe tool chaining
- malicious PDF/email/web content

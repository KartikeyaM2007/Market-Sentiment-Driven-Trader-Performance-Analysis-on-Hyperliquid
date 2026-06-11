from __future__ import annotations

import os
import httpx

class OpenAIProvider:
    name = "openai"

    def __init__(self, model: str = "gpt-4.1-mini") -> None:
        self.model = model
        self.api_key = os.getenv("OPENAI_API_KEY", "")

    async def plan_next_action(self, observation: str, goal: str) -> str:
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is not set")
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": "Return one short browser action only: click(selector), goto(url), wait(text), or stop(reason)."},
                        {"role": "user", "content": f"Goal: {goal}\nObservation: {observation[:4000]}"},
                    ],
                    "temperature": 0,
                },
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"].strip()

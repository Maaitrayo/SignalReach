from __future__ import annotations

import requests

from src.llm.base_llm import LLMClient
from src.utils.models import PromptPayload, ProposalBundle


def _split_sections(content: str) -> ProposalBundle:
    sections = {"email": "", "outline": "", "proposal": "", "suggestions": ""}
    current = "email"
    for line in content.splitlines():
        lowered = line.strip().casefold()
        if lowered == "email":
            current = "email"
            continue
        if lowered.startswith("outline"):
            current = "outline"
            continue
        if lowered.startswith("proposal"):
            current = "proposal"
            continue
        if lowered.startswith("suggestions") or lowered.startswith("improvements"):
            current = "suggestions"
            continue
        sections[current] += line + "\n"
    return ProposalBundle(
        outreach_email=sections["email"].strip(),
        proposal_outline=sections["outline"].strip(),
        proposal=sections["proposal"].strip(),
        improvement_suggestions=sections["suggestions"].strip(),
        raw_response=content,
    )


class MistralClient(LLMClient):
    def __init__(self, api_key: str, model: str, timeout_seconds: int = 60) -> None:
        self._api_key = api_key
        self._model = model
        self._timeout_seconds = timeout_seconds

    def generate(self, prompt: PromptPayload) -> ProposalBundle:
        return _split_sections(self.chat(prompt.system_message, prompt.user_message))

    def chat(self, system_message: str, user_message: str, temperature: float = 0.3) -> str:
        response = requests.post(
            "https://api.mistral.ai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self._model,
                "messages": [
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_message},
                ],
                "temperature": temperature,
            },
            timeout=self._timeout_seconds,
        )
        response.raise_for_status()
        payload = response.json()
        return payload["choices"][0]["message"]["content"]

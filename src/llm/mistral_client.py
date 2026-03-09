from __future__ import annotations

import requests

from src.llm.base_llm import LLMClient
from src.utils.models import PromptPayload, ProposalBundle


def _split_sections(content: str) -> ProposalBundle:
    sections = {"email": "", "proposal": "", "suggestions": ""}
    current = "email"
    for line in content.splitlines():
        lowered = line.strip().casefold()
        if lowered.startswith("proposal"):
            current = "proposal"
            continue
        if lowered.startswith("suggestions") or lowered.startswith("improvements"):
            current = "suggestions"
            continue
        sections[current] += line + "\n"
    return ProposalBundle(
        outreach_email=sections["email"].strip(),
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
        response = requests.post(
            "https://api.mistral.ai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self._model,
                "messages": [
                    {"role": "system", "content": prompt.system_message},
                    {"role": "user", "content": prompt.user_message},
                ],
                "temperature": 0.3,
            },
            timeout=self._timeout_seconds,
        )
        response.raise_for_status()
        payload = response.json()
        content = payload["choices"][0]["message"]["content"]
        return _split_sections(content)

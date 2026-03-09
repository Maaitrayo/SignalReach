from __future__ import annotations

import json

from src.llm.mistral_client import MistralClient
from src.utils.models import CompanyContactProfile


class CompanyContactExtractor:
    def __init__(self, client: MistralClient) -> None:
        self._client = client

    def extract(self, company_name: str, verified_url: str, cleaned_site_text: str) -> CompanyContactProfile:
        content = self._client.chat(
            system_message=(
                "You extract company contact information from website text. "
                "Return JSON only. Capture only information grounded in the provided content."
            ),
            user_message=(
                f"Company: {company_name}\n"
                f"Website: {verified_url}\n\n"
                "Extract all important contact information from the website text below.\n"
                "Return a JSON object with this exact shape:\n"
                "{\n"
                '  "summary": "short summary",\n'
                '  "people": [\n'
                "    {\n"
                '      "name": "string",\n'
                '      "role": "string or null",\n'
                '      "email": "string or null",\n'
                '      "phone": "string or null",\n'
                '      "linkedin": "string or null",\n'
                '      "source_page": "string or null",\n'
                '      "notes": "string or null"\n'
                "    }\n"
                "  ],\n"
                '  "emails": ["string"],\n'
                '  "phone_numbers": ["string"],\n'
                '  "addresses": ["string"],\n'
                '  "social_links": ["string"],\n'
                '  "contact_pages": ["string"],\n'
                '  "booking_links": ["string"],\n'
                '  "forms": ["string"]\n'
                "}\n\n"
                "Rules:\n"
                "- Deduplicate repeated entries.\n"
                "- Prefer exact values from the text.\n"
                "- Do not invent missing people, emails, phones, or URLs.\n"
                "- Include contact and booking pages when explicitly referenced.\n\n"
                f"WEBSITE TEXT\n{cleaned_site_text}"
            ),
        )
        return CompanyContactProfile.model_validate(_parse_json_object(content))


def _parse_json_object(content: str) -> dict[str, object]:
    stripped = content.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        stripped = "\n".join(lines).strip()

    start = stripped.find("{")
    end = stripped.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("LLM did not return a valid JSON object for contact extraction.")
    return json.loads(stripped[start : end + 1])

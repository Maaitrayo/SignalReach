from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

from src.utils.models import AgencyDocument, CompanyResearch, PromptPayload, ProposalBundle


class OutputManager:
    def __init__(self, output_dir: Path) -> None:
        self._output_dir = output_dir
        self._output_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def slugify(value: str) -> str:
        return re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")

    def save_research(self, research: CompanyResearch) -> Path:
        path = self._output_dir / "research" / f"{self.slugify(research.company_name)}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        details_block = "\n".join(
            [
                f"Summary: {research.contact_profile.summary or 'Not found'}",
                f"Emails: {', '.join(research.contact_profile.emails) or 'Not found'}",
                f"Phones: {', '.join(research.contact_profile.phone_numbers) or 'Not found'}",
                f"Addresses: {' | '.join(research.contact_profile.addresses) or 'Not found'}",
                f"Social links: {', '.join(research.contact_profile.social_links) or 'Not found'}",
                f"Contact pages: {', '.join(research.contact_profile.contact_pages) or 'Not found'}",
                f"Booking links: {', '.join(research.contact_profile.booking_links) or 'Not found'}",
                f"Forms: {', '.join(research.contact_profile.forms) or 'Not found'}",
            ]
        )
        people = "\n".join(
            (
                f"- {person.name}"
                f" | role: {person.role or 'Unknown'}"
                f" | email: {person.email or 'Unknown'}"
                f" | phone: {person.phone or 'Unknown'}"
                f" | linkedin: {person.linkedin or 'Unknown'}"
                f" | source: {person.source_page or 'Unknown'}"
                f" | notes: {person.notes or 'None'}"
            )
            for person in research.contact_profile.people
        ) or "- Not found"
        path.write_text(
            (
                f"# {research.company_name}\n\n"
                f"Website: {research.verified_url}\n"
                f"Pages: {research.page_count}\n\n"
                "## Contact Summary\n\n"
                f"{details_block}\n\n"
                "## Named Contacts\n\n"
                f"{people}\n\n"
                "## Cleaned Content\n\n"
                f"{research.cleaned_text}\n"
            ),
            encoding="utf-8",
        )
        return path

    def save_agency_extracts(self, documents: list[AgencyDocument]) -> list[Path]:
        folder = self._output_dir / "agency_extracts"
        folder.mkdir(parents=True, exist_ok=True)
        paths: list[Path] = []
        for document in documents:
            path = folder / f"{self.slugify(document.path.stem)}.txt"
            path.write_text(document.text, encoding="utf-8")
            paths.append(path)
        return paths

    def save_prompt(self, company_name: str, prompt: PromptPayload) -> Path:
        path = self._output_dir / "prompts" / f"{self.slugify(company_name)}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"# System\n\n{prompt.system_message}\n\n# User\n\n{prompt.user_message}\n",
            encoding="utf-8",
        )
        return path

    def save_bundle(self, company_name: str, verified_url: str, bundle: ProposalBundle) -> Path:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        path = self._output_dir / "proposals" / f"{self.slugify(company_name)}-{timestamp}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            (
                f"# {company_name}\n\n"
                f"Website: {verified_url}\n\n"
                "## Outreach Email\n\n"
                f"{bundle.outreach_email}\n\n"
                "## Proposal Outline\n\n"
                f"{bundle.proposal_outline}\n\n"
                "## Proposal\n\n"
                f"{bundle.proposal}\n\n"
                "## Suggestions\n\n"
                f"{bundle.improvement_suggestions}\n"
            ),
            encoding="utf-8",
        )
        return path

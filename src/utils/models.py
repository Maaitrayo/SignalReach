from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SearchCandidate(BaseModel):
    url: str
    title: str = ""
    snippet: str = ""
    score: int = 0


class VerificationResult(BaseModel):
    status: str
    verified_url: str | None = None


class CrawledPage(BaseModel):
    url: str
    title: str | None = None
    cleaned_text: str
    depth: int = 0

    @model_validator(mode="before")
    @classmethod
    def _migrate_legacy_html(cls, payload: object) -> object:
        if not isinstance(payload, dict):
            return payload
        if "cleaned_text" not in payload and "html" in payload:
            payload = dict(payload)
            payload["cleaned_text"] = payload.pop("html")
        return payload


class ContactPerson(BaseModel):
    name: str
    role: str | None = None
    email: str | None = None
    phone: str | None = None
    linkedin: str | None = None
    source_page: str | None = None
    notes: str | None = None


class CompanyContactProfile(BaseModel):
    summary: str = ""
    people: list[ContactPerson] = Field(default_factory=list)
    emails: list[str] = Field(default_factory=list)
    phone_numbers: list[str] = Field(default_factory=list)
    addresses: list[str] = Field(default_factory=list)
    social_links: list[str] = Field(default_factory=list)
    contact_pages: list[str] = Field(default_factory=list)
    booking_links: list[str] = Field(default_factory=list)
    forms: list[str] = Field(default_factory=list)


class CompanyResearch(BaseModel):
    company_name: str
    verified_url: str
    page_count: int
    cleaned_text: str
    contact_profile: CompanyContactProfile = Field(default_factory=CompanyContactProfile)


class AgencyDocument(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    path: Path
    text: str

    def excerpt(self, char_limit: int = 1500) -> str:
        return f"[{self.path.name}]\n{self.text[:char_limit].strip()}"

    def render_for_context(self, mode: str, char_limit: int) -> str:
        normalized_mode = mode.casefold()
        if normalized_mode == "full":
            body = self.text.strip()
        elif normalized_mode == "summary":
            body = self.text[: min(char_limit, 600)].strip()
        else:
            body = self.text[:char_limit].strip()
        return f"[{self.path.name}]\n{body}"

    def to_dict(self) -> dict[str, str]:
        return {"path": str(self.path), "text": self.text}


class CombinedContext(BaseModel):
    company: CompanyResearch
    agency_documents: list[AgencyDocument]
    company_summary: str
    agency_summary: str


class PromptPayload(BaseModel):
    system_message: str
    user_message: str


class ProposalBundle(BaseModel):
    outreach_email: str
    proposal_outline: str
    proposal: str
    improvement_suggestions: str
    raw_response: str


class PipelineState(BaseModel):
    company_name: str
    search_candidates: list[SearchCandidate] = Field(default_factory=list)
    verification: VerificationResult | None = None
    crawled_pages: list[CrawledPage] = Field(default_factory=list)
    company_research: CompanyResearch | None = None
    combined_context: CombinedContext | None = None
    prompt: PromptPayload | None = None
    proposal_bundle: ProposalBundle | None = None

    def to_dict(self) -> dict[str, object]:
        return self.model_dump(mode="json")

    @classmethod
    def from_dict(cls, payload: dict[str, object]) -> "PipelineState":
        return cls.model_validate(payload)

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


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
    html: str
    depth: int = 0


class CompanyResearch(BaseModel):
    company_name: str
    verified_url: str
    page_count: int
    cleaned_text: str


class AgencyDocument(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    path: Path
    text: str

    def excerpt(self, char_limit: int = 1500) -> str:
        return f"[{self.path.name}]\n{self.text[:char_limit].strip()}"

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

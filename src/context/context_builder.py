from __future__ import annotations

from src.utils.models import AgencyDocument, CombinedContext, CompanyResearch


class ContextBuilder:
    def build(
        self,
        company: CompanyResearch,
        agency_documents: list[AgencyDocument],
        agency_context_mode: str,
        agency_context_char_limit: int,
    ) -> CombinedContext:
        company_summary = company.cleaned_text.strip()
        agency_summary = "\n\n".join(
            document.render_for_context(agency_context_mode, agency_context_char_limit)
            for document in agency_documents
            if document.text.strip()
        ).strip()
        return CombinedContext(
            company=company,
            agency_documents=agency_documents,
            company_summary=company_summary,
            agency_summary=agency_summary,
        )

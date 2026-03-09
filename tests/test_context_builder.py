from pathlib import Path

from src.context.context_builder import ContextBuilder
from src.utils.models import AgencyDocument, CompanyResearch


def test_context_builder_uses_configured_excerpt_limit() -> None:
    builder = ContextBuilder()
    company = CompanyResearch(
        company_name="Acme",
        verified_url="https://acme.test",
        page_count=1,
        cleaned_text="Company text",
    )
    document = AgencyDocument(path=Path("deck.pdf"), text="A" * 2000)

    context = builder.build(company, [document], "excerpt", 100)

    assert "[deck.pdf]" in context.agency_summary
    assert "A" * 100 in context.agency_summary
    assert "A" * 101 not in context.agency_summary


def test_context_builder_can_use_full_document_text() -> None:
    builder = ContextBuilder()
    company = CompanyResearch(
        company_name="Acme",
        verified_url="https://acme.test",
        page_count=1,
        cleaned_text="Company text",
    )
    document = AgencyDocument(path=Path("deck.pdf"), text="Agency overview")

    context = builder.build(company, [document], "full", 50)

    assert "Agency overview" in context.agency_summary

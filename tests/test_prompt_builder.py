from pathlib import Path

from src.context.context_builder import ContextBuilder
from src.prompts.proposal_prompt import PromptBuilder
from src.utils.models import AgencyDocument, CompanyContactProfile, CompanyResearch, ContactPerson


def test_prompt_builder_includes_structured_contacts_and_outline_section() -> None:
    company = CompanyResearch(
        company_name="Acme",
        verified_url="https://acme.test",
        page_count=2,
        cleaned_text="Acme builds workflow software.",
        contact_profile=CompanyContactProfile(
            summary="Sales and partnerships contacts are available.",
            emails=["hello@acme.test"],
            phone_numbers=["+1 415 555 0101"],
            people=[
                ContactPerson(
                    name="Jane Doe",
                    role="Partnerships",
                    email="jane@acme.test",
                    source_page="https://acme.test/contact",
                )
            ],
        ),
    )
    context = ContextBuilder().build(
        company,
        [AgencyDocument(path=Path("deck.pdf"), text="We build AI agents and growth systems.")],
        "excerpt",
        300,
    )

    prompt = PromptBuilder().build(context)

    assert "NAMED CONTACTS" in prompt.user_message
    assert "Jane Doe" in prompt.user_message
    assert "Outline" in prompt.user_message
    assert "3-5 bullet outline" in prompt.user_message

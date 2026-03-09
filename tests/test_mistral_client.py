from src.llm.mistral_client import _split_sections


def test_split_sections_parses_outline_block() -> None:
    bundle = _split_sections(
        """Email
Hello there

Outline
- Audit website
- Build outbound automation

Proposal
Detailed proposal

Suggestions
Improve lead routing
"""
    )

    assert bundle.outreach_email == "Hello there"
    assert "- Audit website" in bundle.proposal_outline
    assert bundle.proposal == "Detailed proposal"
    assert bundle.improvement_suggestions == "Improve lead routing"

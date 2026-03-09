from src.llm.contact_extractor import _parse_json_object
from src.utils.models import CompanyContactProfile, CrawledPage


def test_parse_json_object_handles_code_fence() -> None:
    payload = _parse_json_object(
        """```json
        {
          "summary": "Primary contact channels found.",
          "people": [],
          "emails": ["hello@example.com"],
          "phone_numbers": ["+1 415 555 0101"],
          "addresses": [],
          "social_links": [],
          "contact_pages": [],
          "booking_links": [],
          "forms": []
        }
        ```"""
    )

    profile = CompanyContactProfile.model_validate(payload)

    assert profile.summary == "Primary contact channels found."
    assert profile.emails == ["hello@example.com"]


def test_crawled_page_migrates_legacy_html_field() -> None:
    page = CrawledPage.model_validate(
        {
            "url": "https://example.com",
            "title": "Example",
            "html": "already cleaned legacy content",
            "depth": 0,
        }
    )

    assert page.cleaned_text == "already cleaned legacy content"

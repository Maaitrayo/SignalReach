from pathlib import Path

from src.discovery.company_input import load_company_names


def test_load_company_names_skips_duplicates_and_blanks() -> None:
    companies = Path("tests/.companies_fixture.txt")
    companies.write_text("OpenAI\n\nopenai\nAnthropic\n", encoding="utf-8")
    try:
        assert load_company_names(companies) == ["OpenAI", "Anthropic"]
    finally:
        if companies.exists():
            companies.unlink()

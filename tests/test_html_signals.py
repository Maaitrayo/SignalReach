from src.parser.html_parser import extract_website_signals


def test_extract_website_signals_finds_contact_fields() -> None:
    html = """
    <html>
      <body>
        <p>Contact Jane Doe for partnerships.</p>
        <p>Email hello@example.com or call +1 (415) 555-0101</p>
        <p>123 Market Street, Suite 500</p>
        <a href="https://www.linkedin.com/company/example">LinkedIn</a>
      </body>
    </html>
    """

    signals = extract_website_signals(html, "https://example.com")

    assert "Jane Doe" in signals.contact_names
    assert "hello@example.com" in signals.emails
    assert "+1 (415) 555-0101" in signals.phone_numbers
    assert "123 Market Street, Suite 500" in signals.addresses
    assert "https://www.linkedin.com/company/example" in signals.social_links

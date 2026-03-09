from src.parser.html_parser import clean_html_text


def test_clean_html_text_removes_noise_sections() -> None:
    html = """
    <html>
      <body>
        <nav>Menu</nav>
        <main><h1>Product</h1><p>Useful copy</p></main>
        <footer>Footer</footer>
      </body>
    </html>
    """

    cleaned = clean_html_text(html)

    assert "Useful copy" in cleaned
    assert "Menu" not in cleaned
    assert "Footer" not in cleaned

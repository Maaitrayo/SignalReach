from __future__ import annotations

from bs4 import BeautifulSoup


def clean_html_text(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag_name in ("script", "style", "nav", "footer", "noscript", "svg"):
        for tag in soup.find_all(tag_name):
            tag.decompose()
    text = soup.get_text("\n", strip=True)
    return "\n".join(line.strip() for line in text.splitlines() if line.strip())

from __future__ import annotations

from collections import deque
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from src.parser.html_parser import clean_html_text
from src.utils.models import CrawledPage


def _page_title(html: str) -> str | None:
    soup = BeautifulSoup(html, "lxml")
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    return None


def _extract_internal_links(base_url: str, html: str, domain: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    links: list[str] = []
    for anchor in soup.find_all("a", href=True):
        resolved = urljoin(base_url, anchor["href"])
        parsed = urlparse(resolved)
        if parsed.scheme in {"http", "https"} and parsed.netloc == domain:
            links.append(parsed._replace(fragment="").geturl())
    return list(dict.fromkeys(links))


class SiteCrawler:
    def __init__(self, session: requests.Session, max_pages: int, max_depth: int, timeout_seconds: int = 15) -> None:
        self._session = session
        self._max_pages = max_pages
        self._max_depth = max_depth
        self._timeout_seconds = timeout_seconds

    def crawl(self, start_url: str, seed_urls: list[str] | None = None) -> list[CrawledPage]:
        queue: deque[tuple[str, int]] = deque([(start_url, 0)])
        for seed_url in seed_urls or []:
            queue.append((seed_url, 0))

        pages: list[CrawledPage] = []
        visited: set[str] = set()
        domain = urlparse(start_url).netloc

        while queue and len(pages) < self._max_pages:
            url, depth = queue.popleft()
            if url in visited or depth > self._max_depth:
                continue
            visited.add(url)

            try:
                response = self._session.get(url, timeout=self._timeout_seconds)
            except requests.RequestException:
                continue
            if not response.ok or "html" not in response.headers.get("Content-Type", "").lower():
                continue

            pages.append(
                CrawledPage(
                    url=url,
                    title=_page_title(response.text),
                    cleaned_text=clean_html_text(response.text),
                    depth=depth,
                )
            )
            if depth == self._max_depth:
                continue

            for next_url in _extract_internal_links(url, response.text, domain):
                if next_url not in visited:
                    queue.append((next_url, depth + 1))
        return pages

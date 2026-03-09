from __future__ import annotations

from urllib.parse import urljoin, urlparse
from xml.etree import ElementTree

import requests


def default_sitemap_candidates(base_url: str) -> list[str]:
    root = base_url.rstrip("/") + "/"
    return [urljoin(root, "sitemap.xml"), urljoin(root, "sitemap_index.xml")]


def parse_sitemap(xml_text: str) -> list[str]:
    try:
        root = ElementTree.fromstring(xml_text)
    except ElementTree.ParseError:
        return []
    urls: list[str] = []
    for node in root.iter():
        if node.tag.endswith("loc") and node.text:
            urls.append(node.text.strip())
    return urls


class SitemapFetcher:
    def __init__(self, session: requests.Session, timeout_seconds: int = 15) -> None:
        self._session = session
        self._timeout_seconds = timeout_seconds

    def fetch(self, website_url: str) -> list[str]:
        for candidate in default_sitemap_candidates(website_url):
            try:
                response = self._session.get(candidate, timeout=self._timeout_seconds)
            except requests.RequestException:
                continue
            if response.ok and "xml" in response.headers.get("Content-Type", ""):
                urls = parse_sitemap(response.text)
                if urls:
                    return self._filter_same_domain(website_url, urls)
        return []

    @staticmethod
    def _filter_same_domain(base_url: str, urls: list[str]) -> list[str]:
        domain = urlparse(base_url).netloc
        return [url for url in urls if urlparse(url).netloc == domain]

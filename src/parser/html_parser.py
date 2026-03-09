from __future__ import annotations

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from pydantic import BaseModel, Field


def clean_html_text(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag_name in ("script", "style", "nav", "footer", "noscript", "svg"):
        for tag in soup.find_all(tag_name):
            tag.decompose()
    text = soup.get_text("\n", strip=True)
    return "\n".join(line.strip() for line in text.splitlines() if line.strip())


class WebsiteSignals(BaseModel):
    contact_names: list[str] = Field(default_factory=list)
    emails: list[str] = Field(default_factory=list)
    phone_numbers: list[str] = Field(default_factory=list)
    addresses: list[str] = Field(default_factory=list)
    social_links: list[str] = Field(default_factory=list)


EMAIL_PATTERN = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
PHONE_PATTERN = re.compile(r"(?:\+?\d[\d \t().-]{7,}\d)")
ADDRESS_HINTS = ("street", "st.", "road", "rd.", "avenue", "ave", "boulevard", "blvd", "suite", "floor")
SOCIAL_DOMAINS = ("linkedin.com", "x.com", "twitter.com", "facebook.com", "instagram.com", "youtube.com")
CONTACT_NAME_PATTERN = re.compile(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})\b")


def extract_website_signals(html: str, base_url: str) -> WebsiteSignals:
    soup = BeautifulSoup(html, "lxml")
    text = clean_html_text(html)

    emails = _unique(EMAIL_PATTERN.findall(text))
    phone_numbers = _unique(_normalize_phone(match) for match in PHONE_PATTERN.findall(text))
    addresses = _extract_addresses(text)
    contact_names = _extract_contact_names(text)
    social_links = _extract_social_links(soup, base_url)

    return WebsiteSignals(
        contact_names=contact_names,
        emails=emails,
        phone_numbers=phone_numbers,
        addresses=addresses,
        social_links=social_links,
    )


def _extract_contact_names(text: str) -> list[str]:
    names: list[str] = []
    for line in text.splitlines():
        lowered = line.casefold()
        if any(marker in lowered for marker in ("contact", "reach out", "email", "call", "speak with", "talk to")):
            for match in CONTACT_NAME_PATTERN.findall(line):
                cleaned = re.sub(
                    r"^(?:Contact|Reach Out To|Email|Call|Speak With|Talk To)\s+",
                    "",
                    match.strip(),
                )
                names.append(cleaned)
    return _unique(names)


def _extract_addresses(text: str) -> list[str]:
    addresses: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        lowered = stripped.casefold()
        if any(hint in lowered for hint in ADDRESS_HINTS) and any(char.isdigit() for char in stripped):
            addresses.append(stripped)
    return _unique(addresses)


def _extract_social_links(soup: BeautifulSoup, base_url: str) -> list[str]:
    links: list[str] = []
    for anchor in soup.find_all("a", href=True):
        href = urljoin(base_url, anchor["href"])
        lowered = href.casefold()
        if any(domain in lowered for domain in SOCIAL_DOMAINS):
            links.append(href)
    return _unique(links)


def _normalize_phone(phone: str) -> str:
    return " ".join(phone.split())


def _unique(values) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if not value:
            continue
        if value in seen:
            continue
        seen.add(value)
        result.append(value)
    return result

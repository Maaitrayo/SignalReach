from __future__ import annotations

from urllib.parse import urlparse

from ddgs import DDGS

from src.utils.models import SearchCandidate


def score_candidate(company_name: str, candidate_url: str, title: str, body: str) -> int:
    score = 0
    normalized_name = company_name.casefold()
    haystack = f"{title} {body} {candidate_url}".casefold()
    if normalized_name in haystack:
        score += 5
    hostname = urlparse(candidate_url).netloc.casefold()
    for token in normalized_name.split():
        if token and token in hostname:
            score += 2
    if hostname.startswith("www."):
        score += 1
    if any(bad in hostname for bad in ("linkedin.com", "facebook.com", "instagram.com", "x.com")):
        score -= 5
    return score


class CompanySearcher:
    def search(self, company_name: str, limit: int = 5) -> list[SearchCandidate]:
        query = f"{company_name} official website"
        candidates: list[SearchCandidate] = []
        try:
            with DDGS() as ddgs:
                for item in ddgs.text(query, max_results=limit):
                    url = item.get("href") or item.get("url")
                    if not url:
                        continue
                    title = item.get("title", "")
                    snippet = item.get("body", "")
                    candidates.append(
                        SearchCandidate(
                            url=url,
                            title=title,
                            snippet=snippet,
                            score=score_candidate(company_name, url, title, snippet),
                        )
                    )
        except Exception:
            return []
        return sorted(candidates, key=lambda candidate: candidate.score, reverse=True)

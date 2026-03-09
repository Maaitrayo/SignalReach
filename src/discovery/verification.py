from __future__ import annotations

from src.utils.models import SearchCandidate, VerificationResult


def prompt_for_website_confirmation(
    company_name: str,
    candidates: list[SearchCandidate],
) -> VerificationResult:
    while True:
        print(f"Detected website candidates for {company_name}:")
        if not candidates:
            print("  No search candidates found.")
        for index, candidate in enumerate(candidates, start=1):
            print(f"  {index}. {candidate.url} | {candidate.title}")
        print("Choose a number, type a corrected URL, or type 'skip'.")
        user_input = input("> ").strip()

        if user_input.casefold() == "skip":
            return VerificationResult(status="skipped", verified_url=None)
        if user_input.isdigit():
            selected = int(user_input)
            if 1 <= selected <= len(candidates):
                return VerificationResult(status="confirmed", verified_url=candidates[selected - 1].url)
        if user_input.startswith("http://") or user_input.startswith("https://"):
            return VerificationResult(status="corrected", verified_url=user_input)
        print("Invalid selection. Enter a number, full URL, or 'skip'.")

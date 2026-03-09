from __future__ import annotations

from src.utils.models import CombinedContext, PromptPayload


class PromptBuilder:
    def build(self, context: CombinedContext) -> PromptPayload:
        return PromptPayload(
            system_message=(
                "You are an AI business development assistant. Produce a concise outreach email, "
                "a short technical proposal, and a list of AI or software improvement suggestions."
            ),
            user_message=(
                f"COMPANY\nName: {context.company.company_name}\nWebsite: {context.company.verified_url}\n\n"
                f"COMPANY CONTEXT\n{context.company_summary}\n\n"
                f"AGENCY CONTEXT\n{context.agency_summary}\n\n"
                "OUTPUT FORMAT\n"
                "Email\n<email>\n\nProposal\n<proposal>\n\nSuggestions\n<suggestions>"
            ),
        )

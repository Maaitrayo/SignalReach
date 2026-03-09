from __future__ import annotations

from src.utils.models import CombinedContext, PromptPayload


class PromptBuilder:
    def build(self, context: CombinedContext) -> PromptPayload:
        profile = context.company.contact_profile
        detail_block = "\n".join(
            [
                f"Contact summary: {profile.summary or 'Not found'}",
                f"General emails: {', '.join(profile.emails) or 'Not found'}",
                f"General phones: {', '.join(profile.phone_numbers) or 'Not found'}",
                f"Addresses: {' | '.join(profile.addresses) or 'Not found'}",
                f"Social links: {', '.join(profile.social_links) or 'Not found'}",
                f"Contact pages: {', '.join(profile.contact_pages) or 'Not found'}",
                f"Booking links: {', '.join(profile.booking_links) or 'Not found'}",
                f"Forms: {', '.join(profile.forms) or 'Not found'}",
            ]
        )
        people = "\n".join(
            (
                f"- {person.name}"
                f" | role: {person.role or 'Unknown'}"
                f" | email: {person.email or 'Unknown'}"
                f" | phone: {person.phone or 'Unknown'}"
                f" | linkedin: {person.linkedin or 'Unknown'}"
                f" | source: {person.source_page or 'Unknown'}"
            )
            for person in profile.people
        ) or "- No named contacts found"
        return PromptPayload(
            system_message=(
                "You are an AI business development assistant. Produce a concise outreach email, "
                "a proposal outline, a short technical proposal, and a list of AI or software improvement suggestions."
            ),
            user_message=(
                f"COMPANY\nName: {context.company.company_name}\nWebsite: {context.company.verified_url}\n\n"
                f"COMPANY DETAILS\n{detail_block}\n\n"
                f"NAMED CONTACTS\n{people}\n\n"
                f"COMPANY CONTEXT\n{context.company_summary}\n\n"
                f"AGENCY CONTEXT\n{context.agency_summary}\n\n"
                "AGENCY PROPOSAL OUTLINE REQUIREMENTS\n"
                "Create a 3-5 bullet outline summarizing what the agency can do for this company.\n"
                "Base every bullet on the extracted company and agency content.\n"
                "Keep the outline concrete and scoped like a summary of the final proposal.\n\n"
                "OUTPUT FORMAT\n"
                "Email\n<email>\n\n"
                "Outline\n<outline>\n\n"
                "Proposal\n<proposal>\n\n"
                "Suggestions\n<suggestions>"
            ),
        )

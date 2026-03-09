from __future__ import annotations

from abc import ABC, abstractmethod

from src.utils.models import PromptPayload, ProposalBundle


class LLMClient(ABC):
    @abstractmethod
    def generate(self, prompt: PromptPayload) -> ProposalBundle:
        raise NotImplementedError

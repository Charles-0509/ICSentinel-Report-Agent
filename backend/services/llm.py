from __future__ import annotations

import os
from abc import ABC, abstractmethod
from typing import Any


class LLMProvider(ABC):
    @abstractmethod
    def enhance_summary(self, summary: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError


class TemplateProvider(LLMProvider):
    def enhance_summary(self, summary: dict[str, Any]) -> dict[str, Any]:
        return summary


class OpenAIProvider(LLMProvider):
    """Optional placeholder provider.

    The core agent never depends on network calls. This class documents the extension
    point and keeps classroom demos stable even without API credentials.
    """

    def enhance_summary(self, summary: dict[str, Any]) -> dict[str, Any]:
        enhanced = dict(summary)
        enhanced["llm_note"] = "已检测到 OPENAI_API_KEY，可在此扩展摘要润色逻辑。"
        return enhanced


def get_llm_provider(enabled: bool) -> LLMProvider:
    if enabled and os.getenv("OPENAI_API_KEY"):
        return OpenAIProvider()
    return TemplateProvider()

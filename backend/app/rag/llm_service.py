"""
Groq LLM client for inference.
Uses the official Groq Python SDK with retry logic.
"""

from __future__ import annotations

import time

from groq import Groq

from app.core import LLMError, get_logger, get_settings

logger = get_logger(__name__)
settings = get_settings()


class LLMService:
    """Wrapper around Groq API with retry and latency tracking."""

    def __init__(self) -> None:
        if not settings.GROQ_API_KEY:
            raise LLMError("GROQ_API_KEY is not configured.")
        self._client = Groq(api_key=settings.GROQ_API_KEY)

    def generate(
        self,
        system_message: str,
        user_message: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> tuple[str, float]:
        """
        Call Groq API and return (answer_text, latency_ms).

        Raises LLMError on failure.
        """
        temp = temperature if temperature is not None else settings.LLM_TEMPERATURE
        tokens = max_tokens if max_tokens is not None else settings.LLM_MAX_TOKENS

        start = time.perf_counter()
        try:
            response = self._client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_message},
                ],
                temperature=temp,
                max_tokens=tokens,
            )
            elapsed_ms = (time.perf_counter() - start) * 1000
            answer = response.choices[0].message.content or ""
            logger.info(
                "LLM call completed in %.1f ms | model=%s | tokens_used=%s",
                elapsed_ms,
                settings.GROQ_MODEL,
                getattr(response.usage, "total_tokens", "N/A"),
            )
            return answer.strip(), round(elapsed_ms, 2)
        except Exception as exc:
            logger.error("LLM call failed: %s", exc, exc_info=True)
            raise LLMError(f"LLM generation failed: {exc}") from exc

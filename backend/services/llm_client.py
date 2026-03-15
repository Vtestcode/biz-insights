"""
Thin wrapper around the OpenAI Python client.

Reads OPENAI_API_KEY from environment variables (via config.settings).
All LLM calls in the app go through this module so we have a single
place to swap models, add retry logic, or add token budgets later.
"""

from __future__ import annotations

import json
import logging

from openai import OpenAI

from backend.config import settings

logger = logging.getLogger(__name__)

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        if not settings.openai_api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is not set. "
                "Set it as an environment variable or in a .env file."
            )
        _client = OpenAI(api_key=settings.openai_api_key)
    return _client


def chat_json(
    system_prompt: str,
    user_prompt: str,
    *,
    model: str | None = None,
    temperature: float = 0.3,
    max_tokens: int = 4096,
) -> dict:
    """
    Send a chat completion request and parse the response as JSON.

    Uses response_format={"type": "json_object"} so the model is
    constrained to return valid JSON.
    """
    client = _get_client()
    model = model or settings.openai_model

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
        max_tokens=max_tokens,
        response_format={"type": "json_object"},
    )

    text = response.choices[0].message.content or "{}"
    logger.debug("LLM raw response: %s", text[:500])

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        logger.error("Failed to parse LLM JSON: %s", text[:1000])
        return {"error": "LLM returned invalid JSON", "raw": text[:1000]}

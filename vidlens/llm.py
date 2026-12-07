"""Thin wrapper around any OpenAI-compatible endpoint, with retry on transient errors."""
import time
from functools import lru_cache

from .config import Settings


@lru_cache(maxsize=4)
def client(base_url: str, api_key: str):
    from openai import OpenAI
    if not api_key:
        raise RuntimeError("LLM_API_KEY is not set. Copy .env.example to .env and add a key.")
    return OpenAI(base_url=base_url, api_key=api_key, max_retries=0, timeout=90)


def chat(settings: Settings, model: str, messages: list[dict], max_tokens: int = 1200) -> str:
    from openai import APIConnectionError, InternalServerError, RateLimitError

    retryable = (RateLimitError, InternalServerError, APIConnectionError)
    c = client(settings.base_url, settings.api_key)
    delay = 5
    for attempt in range(6):
        try:
            r = c.chat.completions.create(
                model=model, messages=messages, max_tokens=max_tokens, temperature=0.2
            )
            return (r.choices[0].message.content or "").strip()
        except retryable as e:
            print(f"  [api] {type(e).__name__}, retrying in {delay}s ({attempt + 1}/6)", flush=True)
            if attempt == 5:
                raise RuntimeError(
                    "The AI provider is overloaded or rate-limited. Wait a minute and retry."
                ) from e
            time.sleep(delay)
            delay = min(delay * 2, 60)
    return ""

"""Thin wrapper around any OpenAI-compatible endpoint."""
from functools import lru_cache

from .config import Settings


@lru_cache(maxsize=4)
def client(base_url: str, api_key: str):
    from openai import OpenAI
    if not api_key:
        raise RuntimeError("LLM_API_KEY is not set. Copy .env.example to .env and add a key.")
    return OpenAI(base_url=base_url, api_key=api_key)


def chat(settings: Settings, model: str, messages: list[dict], max_tokens: int = 1200) -> str:
    c = client(settings.base_url, settings.api_key)
    r = c.chat.completions.create(model=model, messages=messages, max_tokens=max_tokens, temperature=0.2)
    return (r.choices[0].message.content or "").strip()

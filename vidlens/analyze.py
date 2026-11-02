"""LLM analysis over the timeline: map-reduce summary and grounded Q&A."""
from .config import Settings
from .llm import chat
from .timeline import chunk_text

SYSTEM = (
    "You analyse videos from a timestamped timeline made of SPEECH (transcript) and "
    "SCREEN (visual descriptions). Be accurate, cite timestamps like [02:15], and say "
    "so when something is not in the timeline. Never invent content."
)

SUMMARY_PROMPT = """Produce:
1. **Overview** (3-5 sentences)
2. **Key points** (bullets, each with a timestamp)
3. **Notable visuals** (charts, slides, demos, on-screen text, with timestamps)
4. **Claims worth fact-checking** (if any)

Timeline:
{timeline}"""


def _ask(settings: Settings, user: str, max_tokens: int = 1200) -> str:
    return chat(settings, settings.llm_model,
                [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
                max_tokens=max_tokens)


def summarize(settings: Settings, timeline: str) -> str:
    chunks = chunk_text(timeline)
    if len(chunks) == 1:
        return _ask(settings, SUMMARY_PROMPT.format(timeline=chunks[0]))
    partials = [
        _ask(settings, "Summarise this part of a video in detail, keep timestamps:\n\n" + c, 700)
        for c in chunks
    ]
    merged = "\n\n".join(f"Part {i+1}:\n{p}" for i, p in enumerate(partials))
    return _ask(settings, SUMMARY_PROMPT.format(timeline=merged))


def answer(settings: Settings, timeline: str, question: str) -> str:
    chunks = chunk_text(timeline, max_chars=60000)
    context = chunks[0] if len(chunks) == 1 else "\n".join(chunks)
    return _ask(settings, f"Timeline:\n{context}\n\nQuestion: {question}\n\nAnswer with timestamps.")

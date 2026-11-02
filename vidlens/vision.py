"""Describe keyframes with a vision-language model (API or any OpenAI-compatible server)."""
import base64
from concurrent.futures import ThreadPoolExecutor

from .config import Settings
from .llm import chat
from .scenes import Keyframe

PROMPT = (
    "You are analysing one frame from a video. In at most 3 sentences: describe what is "
    "shown, transcribe any clearly visible on-screen text verbatim, and summarise any "
    "chart/slide/diagram content. Do not speculate beyond what is visible."
)


def _describe(settings: Settings, kf: Keyframe) -> str:
    b64 = base64.b64encode(kf.path.read_bytes()).decode()
    msg = [{
        "role": "user",
        "content": [
            {"type": "text", "text": PROMPT},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
        ],
    }]
    try:
        return chat(settings, settings.vision_model, msg, max_tokens=250)
    except Exception as e:
        return f"[frame description unavailable: {str(e)[:80]}]"


def describe_frames(settings: Settings, frames: list[Keyframe], workers: int = 4) -> list[tuple[float, str]]:
    with ThreadPoolExecutor(max_workers=workers) as ex:
        texts = list(ex.map(lambda k: _describe(settings, k), frames))
    return [(k.t, t) for k, t in zip(frames, texts)]

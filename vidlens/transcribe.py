"""Speech-to-text with faster-whisper (CPU friendly, int8)."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


@dataclass
class Segment:
    start: float
    end: float
    text: str


@lru_cache(maxsize=2)
def _load(size: str):
    from faster_whisper import WhisperModel
    return WhisperModel(size, device="cpu", compute_type="int8")


def transcribe(audio: Path, size: str = "base", language: str | None = "en") -> list[Segment]:
    model = _load(size)
    segments, _info = model.transcribe(
        str(audio), language=language, vad_filter=True, beam_size=5
    )
    return [Segment(s.start, s.end, s.text.strip()) for s in segments if s.text.strip()]

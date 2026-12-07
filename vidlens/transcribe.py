"""Speech-to-text with faster-whisper (CPU friendly, int8)."""
import wave
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np


@dataclass
class Segment:
    start: float
    end: float
    text: str


@lru_cache(maxsize=2)
def _load(size: str):
    from faster_whisper import WhisperModel
    return WhisperModel(size, device="cpu", compute_type="int8")


def _read_wav(path: Path) -> np.ndarray:
    """Read our 16 kHz mono 16-bit WAV into the float32 array Whisper expects."""
    with wave.open(str(path), "rb") as w:
        frames = w.readframes(w.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


def transcribe(audio: Path, size: str = "base", language: str | None = "en") -> list[Segment]:
    model = _load(size)
    segments, _info = model.transcribe(
        _read_wav(audio), language=language, vad_filter=True, beam_size=5
    )
    return [Segment(s.start, s.end, s.text.strip()) for s in segments if s.text.strip()]
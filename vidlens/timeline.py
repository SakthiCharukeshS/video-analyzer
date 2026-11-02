"""Merge speech and visuals into one chronological, LLM-ready timeline."""
from dataclasses import dataclass

from .transcribe import Segment


@dataclass
class Event:
    t: float
    kind: str   # "SPEECH" | "SCREEN"
    text: str


def fmt_ts(t: float) -> str:
    t = int(t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def build(segments: list[Segment], visuals: list[tuple[float, str]]) -> list[Event]:
    events = [Event(s.start, "SPEECH", s.text) for s in segments]
    events += [Event(t, "SCREEN", d) for t, d in visuals]
    # on ties show the screen description before speech
    events.sort(key=lambda e: (e.t, e.kind != "SCREEN"))
    return events


def to_text(events: list[Event]) -> str:
    return "\n".join(f"[{fmt_ts(e.t)}] {e.kind}: {e.text}" for e in events)


def chunk_text(text: str, max_chars: int = 12000) -> list[str]:
    """Split on line boundaries so timestamps are never cut in half."""
    chunks, cur, size = [], [], 0
    for line in text.splitlines():
        if size + len(line) > max_chars and cur:
            chunks.append("\n".join(cur))
            cur, size = [], 0
        cur.append(line)
        size += len(line) + 1
    if cur:
        chunks.append("\n".join(cur))
    return chunks

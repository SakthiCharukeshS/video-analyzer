"""End-to-end orchestration."""
from dataclasses import dataclass
from typing import Callable

from . import analyze, ingest, scenes, timeline, transcribe, vision
from .config import Settings, get_settings


@dataclass
class Result:
    summary: str
    timeline_text: str
    answer: str = ""
    job_dir: str = ""


def run(source: str, question: str = "", settings: Settings | None = None,
        progress: Callable[[float, str], None] | None = None) -> Result:
    s = settings or get_settings()
    p = progress or (lambda frac, msg: None)

    p(0.05, "Fetching video...")
    video, audio, job_dir = ingest.prepare(source, s)
    duration = ingest.probe_duration(video)

    p(0.20, "Transcribing audio...")
    segments = transcribe.transcribe(audio, s.whisper_size)

    p(0.45, "Extracting keyframes...")
    frames = scenes.keyframes(video, duration, job_dir, s.max_frames, s.frame_width)

    p(0.55, f"Describing {len(frames)} frames...")
    visuals = vision.describe_frames(s, frames)

    p(0.80, "Building timeline...")
    text = timeline.to_text(timeline.build(segments, visuals))

    p(0.88, "Analysing...")
    summary = analyze.summarize(s, text)
    ans = analyze.answer(s, text, question) if question.strip() else ""

    p(1.0, "Done")
    return Result(summary=summary, timeline_text=text, answer=ans, job_dir=str(job_dir))

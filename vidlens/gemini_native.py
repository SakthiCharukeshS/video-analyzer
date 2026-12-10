"""Fast mode: send the video (YouTube link or uploaded file) straight to Gemini.

Google fetches/processes the video on its own servers, so there is no download, no local
Whisper and no frame extraction. Long videos are analysed one segment (default 60 min) at
a time; the caller keeps state and asks for the next segment.
"""
import re
import time
from functools import lru_cache
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .config import Settings
from .timeline import fmt_ts

# MM:SS (minutes may exceed 59). Not part of a longer H:MM:SS or a decimal.
_TS = re.compile(r"(?<![\d:])(\d{1,3}):([0-5]\d)(?![\d:])")


@dataclass
class FastResult:
    text: str
    start_s: int
    end_s: int
    has_more: bool          # True / unknown -> offer "continue"
    duration_s: float | None


def is_url(s: str) -> bool:
    return s.startswith(("http://", "https://"))


def _secs(m: re.Match) -> int:
    return int(m.group(1)) * 60 + int(m.group(2))


def shift_timestamps(text: str, offset_s: int) -> str:
    """Make every MM:SS in `text` absolute (relative to the whole video).

    The model usually reports times relative to the clip it was given. If every timestamp
    already looks absolute (>= offset), we only reformat them.
    """
    if offset_s <= 0:
        return text
    found = [_secs(m) for m in _TS.finditer(text)]
    already_absolute = bool(found) and min(found) >= offset_s - 30
    add = 0 if already_absolute else offset_s
    return _TS.sub(lambda m: fmt_ts(_secs(m) + add), text)


def plan_segment(start_min: float, segment_min: float, duration_s: float | None):
    """Return (start_s, end_s, has_more). has_more is True when unknown."""
    start_s = int(start_min * 60)
    end_s = start_s + int(segment_min * 60)
    has_more = True
    if duration_s:
        if start_s >= duration_s:
            raise ValueError(
                f"Start ({fmt_ts(start_s)}) is past the end of the video ({fmt_ts(duration_s)})."
            )
        if end_s >= duration_s:
            end_s, has_more = int(duration_s), False
    return start_s, end_s, has_more


LECTURE_FORMAT = """Produce EXACTLY these four sections, with these exact headings, in this order:

## Chapters
- [MM:SS] Chapter title (one line each; 4-10 chapters for this clip)

## Key terms
- **Term**: one-sentence definition as taught in the video

## Study notes
Organised bullets under short sub-headings. Put a [MM:SS] timestamp on every main point. Include formulas (plain text), worked examples, steps, and what is shown on slides, board or screen.

## Quiz
5 multiple-choice questions about this clip. Each has options A-D, then a line "Answer: X" after the options."""


def build_prompt(question: str, prior: str, start_s: int, end_s: int, part_index: int) -> str:
    parts = [
        "You are turning a lecture or tutorial video into study notes. Use BOTH the audio and "
        "the visuals (slides, whiteboard, code, diagrams, on-screen text).",
        "Write every timestamp as MM:SS measured from the START OF THE CLIP YOU WERE GIVEN "
        "(never H:MM:SS), in square brackets like [02:15].",
        "Never invent content. If speech is unclear or something is not visible, say so "
        "instead of guessing. Spell names and technical terms exactly as spoken or shown.",
        "Write math in plain text (for example V_t = V_t-1 + inflow - outflow). "
        "Do not use LaTeX or dollar signs.",
    ]
    if part_index > 0:
        parts.append(
            f"This clip is part {part_index + 1} of a longer video, starting at "
            f"{fmt_ts(start_s)}. Earlier parts were summarised as:\n---\n{prior[-5000:]}\n---\n"
            "Do not repeat earlier material; focus on this part."
        )
    parts.append(LECTURE_FORMAT)
    if question.strip():
        parts.append(
            "After the Quiz add a fifth section `## Your question` that answers this directly "
            f"with the actual answer: {question.strip()} Cite timestamps. Do not refer the reader "
            "to other sections or say that notes were compiled; if this clip does not cover it, say so."
        )
    return "\n\n".join(parts)


def _friendly(e) -> str:
    code = getattr(e, "code", None)
    msg = str(getattr(e, "message", "") or e)[:300]
    if code == 400:
        return ("Gemini could not read this video. It may be private, age-restricted, "
                "removed, or the model name is wrong. Details: " + msg)
    if code in (401, 403):
        return "API key rejected. Check your Gemini API key. Details: " + msg
    if code == 404:
        return "Model not found. Set GEMINI_MODEL to a current model name. Details: " + msg
    if code == 429:
        return ("Quota reached (the free tier has daily limits on video). "
                "Wait, or use your own API key. Details: " + msg)
    return msg


def _retry(fn, log: Callable[[str], None]):
    from google.genai import errors

    delay = 5
    for attempt in range(6):
        try:
            return fn()
        except errors.APIError as e:
            code = getattr(e, "code", None)
            server_error = code in (500, 502, 503, 504) and attempt < 5
            rate_limited = code == 429 and attempt < 2   # daily quota won't clear by waiting
            if server_error or rate_limited:
                log(f"Gemini busy ({code}), retrying in {delay}s...")
                time.sleep(delay)
                delay = min(delay * 2, 60)
                continue
            raise RuntimeError(_friendly(e)) from e


@lru_cache(maxsize=64)
def _duration(source: str) -> float | None:
    """Best-effort duration; None if unknown (blocked, no ffmpeg, ...)."""
    try:
        if is_url(source):
            import yt_dlp
            opts = {"quiet": True, "noplaylist": True, "skip_download": True,
                    "ignore_no_formats_error": True}
            with yt_dlp.YoutubeDL(opts) as ydl:
                return float(ydl.extract_info(source, download=False).get("duration") or 0) or None
        from .ingest import probe_duration
        return probe_duration(Path(source))
    except Exception:
        return None


def make_client(settings: Settings):
    from google import genai
    from google.genai import types

    if not settings.api_key:
        raise RuntimeError("No Gemini API key. Add LLM_API_KEY to .env or paste one in the UI.")
    return genai.Client(
        api_key=settings.api_key,
        http_options=types.HttpOptions(timeout=settings.api_timeout_s * 1000),
    )


def upload_file(client, path: str, log: Callable[[str], None]):
    f = client.files.upload(file=path)
    while f.state is not None and f.state.name == "PROCESSING":
        log("Google is processing the uploaded video...")
        time.sleep(3)
        f = client.files.get(name=f.name)
    if f.state is not None and f.state.name == "FAILED":
        raise RuntimeError("Google could not process this video file.")
    return f


def delete_file(client, f) -> None:
    try:
        client.files.delete(name=f.name)     # don't leave users' videos on Google's side
    except Exception:
        pass


def analyze_fast(settings: Settings, source: str, question: str = "", start_min: float = 0,
                 prior: str = "", part_index: int = 0,
                 progress: Callable[[str], None] | None = None,
                 client=None, uploaded=None) -> FastResult:
    from google.genai import types

    log = progress or (lambda m: None)
    client = client or make_client(settings)

    log("Checking video length...")
    duration = _duration(source)
    start_s, end_s, has_more = plan_segment(start_min, settings.segment_minutes, duration)

    meta = types.VideoMetadata(start_offset=f"{start_s}s", end_offset=f"{end_s}s")
    own_upload = None
    if is_url(source):
        video = types.Part(file_data=types.FileData(file_uri=source), video_metadata=meta)
    else:
        f = uploaded
        if f is None:
            log("Uploading video to Google...")
            f = own_upload = upload_file(client, source, log)
        video = types.Part(
            file_data=types.FileData(file_uri=f.uri, mime_type=f.mime_type), video_metadata=meta
        )

    seg_minutes = (end_s - start_s) / 60
    cfg = {"temperature": 0.2}
    if seg_minutes > settings.low_res_above_minutes:
        cfg["media_resolution"] = types.MediaResolution.MEDIA_RESOLUTION_LOW
    prompt = build_prompt(question, prior, start_s, end_s, part_index)

    log(f"Gemini is watching {fmt_ts(start_s)} - {fmt_ts(end_s)}...")
    try:
        resp = _retry(
            lambda: client.models.generate_content(
                model=settings.gemini_model,
                contents=types.Content(parts=[video, types.Part(text=prompt)]),
                config=types.GenerateContentConfig(**cfg),
            ),
            log,
        )
    finally:
        if own_upload is not None:
            delete_file(client, own_upload)
    text = shift_timestamps((resp.text or "").strip(), start_s)
    return FastResult(text, start_s, end_s, has_more, duration)

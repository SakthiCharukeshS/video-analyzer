"""Lecture mode: run every part of a long video, merge into one set of study notes."""
import math
import re
from dataclasses import dataclass
from typing import Callable

from .config import Settings
from .gemini_native import (FastResult, _duration, analyze_fast, delete_file, is_url,
                            make_client, upload_file)
from .security import validate_source
from .timeline import fmt_ts

KEYS = ("chapters", "key terms", "study notes", "quiz", "your question")
_H2 = re.compile(r"^##\s+(.+?)\s*$", re.M)
_YT_ID = re.compile(r"(?:v=|youtu\.be/|/shorts/|/embed/|/live/)([A-Za-z0-9_-]{11})")
_TS = r"(?:\d{1,2}:[0-5]\d:[0-5]\d|\d{1,3}:[0-5]\d)"
_SEP = r"\s*(?:[–—-]|,|;|&|to|and)\s*"
# a bracketed list/range of timestamps, OR a bare timestamp (single pass, so nothing is linked twice)
_LINK = re.compile(rf"\[\s*({_TS}(?:{_SEP}{_TS})*)\s*\]|(?<![\d:])({_TS})(?![\d:])")
_ONE = re.compile(_TS)


@dataclass
class LectureResult:
    markdown: str
    n_parts: int
    duration_s: float | None
    truncated: bool
    warning: str | None = None


def split_sections(text: str) -> dict[str, str]:
    marks = list(_H2.finditer(text))
    out = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        title = re.sub(r"^[\d\.\)\s]+", "", m.group(1)).strip().lower()
        out[title] = text[m.end():end].strip()
    return out


def merge_lecture(parts: list[FastResult], truncated: bool = False, warning: str | None = None) -> str:
    multi = len(parts) > 1
    secs = [split_sections(p.text) for p in parts]

    def label(i: int, p: FastResult) -> str:
        return f"Part {i + 1} ({fmt_ts(p.start_s)} - {fmt_ts(p.end_s)})"

    out = ["# Lecture notes"]

    def combine(key: str, title: str, per_part: bool) -> None:
        blocks = [(label(i, p), s[key]) for i, (p, s) in enumerate(zip(parts, secs)) if s.get(key)]
        if not blocks:
            return
        out.append(f"## {title}")
        if per_part and multi:
            for lab, body in blocks:
                out.extend([f"### {lab}", body])
        else:
            out.append("\n".join(body for _, body in blocks))

    combine("chapters", "Chapters", False)
    combine("key terms", "Key terms", False)
    combine("study notes", "Study notes", True)
    combine("quiz", "Quiz", True)
    combine("your question", "Your question", True)

    for i, (p, s) in enumerate(zip(parts, secs)):   # model ignored the format: keep its text
        if not any(k in s for k in KEYS):
            out.extend([f"### {label(i, p)} (unformatted)", p.text])
    if truncated:
        out.append(f"*Only the first {len(parts)} parts were analysed (length limit).*")
    if warning:
        out.append(f"*{warning}*")
    return "\n\n".join(out)


def youtube_id(url: str) -> str | None:
    m = _YT_ID.search(url or "")
    return m.group(1) if m else None


def _seconds(stamp: str) -> int:
    nums = [int(x) for x in stamp.split(":")]
    return nums[0] * 3600 + nums[1] * 60 + nums[2] if len(nums) == 3 else nums[0] * 60 + nums[1]


def linkify(text: str, url: str) -> str:
    """Turn [MM:SS], [MM:SS - MM:SS] and bare timestamps into links to that moment on YouTube."""
    vid = youtube_id(url)
    if not vid:
        return text
    base = f"https://www.youtube.com/watch?v={vid}&t="

    def link(stamp: str) -> str:
        return f"[{stamp}]({base}{_seconds(stamp)}s)"

    def repl(m: re.Match) -> str:
        if m.group(1) is not None:                       # bracketed single / range / list
            return _ONE.sub(lambda t: link(t.group(0)), m.group(1))
        return link(m.group(2))

    return _LINK.sub(repl, text)


def analyze_lecture(settings: Settings, source: str, question: str = "",
                    progress: Callable[[str], None] | None = None) -> LectureResult:
    log = progress or (lambda m: None)
    validate_source(source, settings.max_upload_mb)
    duration = _duration(source)
    total = math.ceil(duration / (settings.segment_minutes * 60)) if duration else None
    parts: list[FastResult] = []
    prior, start_min = "", 0.0
    warning = None

    client = make_client(settings)
    uploaded = None
    try:
        if not is_url(source):                 # upload once, reuse for every part
            log("Uploading video to Google...")
            uploaded = upload_file(client, source, log)

        while len(parts) < settings.max_parts:
            n = len(parts)
            tag = f"Part {n + 1}" + (f" of {total}" if total else "")
            try:
                r = analyze_fast(settings, source, question, start_min, prior, n,
                                 progress=lambda m, t=tag: log(f"{t}: {m}"),
                                 client=client, uploaded=uploaded)
            except ValueError:                 # start is past the end of a known-length video
                break
            except RuntimeError as e:
                if n == 0:
                    raise                      # nothing to show: report the error
                if duration:                   # keep what we have, say what went wrong
                    warning = f"Part {n + 1} failed ({str(e)[:150]}). Showing the parts that completed."
                break                          # unknown length: assume the video simply ended
            if not r.text.strip():
                break
            parts.append(r)
            prior = (prior + "\n" + r.text)[-5000:]
            if not r.has_more:
                break
            start_min = r.end_s / 60
    finally:
        if uploaded is not None:
            delete_file(client, uploaded)

    if not parts:
        raise RuntimeError("Nothing could be analysed for this video.")
    truncated = len(parts) == settings.max_parts and parts[-1].has_more and warning is None
    md = merge_lecture(parts, truncated, warning)
    if is_url(source):
        md = linkify(md, source)
    return LectureResult(md, len(parts), duration, truncated, warning)

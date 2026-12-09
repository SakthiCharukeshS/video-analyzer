"""Lecture mode: run every part of a long video, merge into one set of study notes."""
import math
import re
from dataclasses import dataclass
from typing import Callable

from .config import Settings
from .gemini_native import FastResult, _duration, analyze_fast, is_url
from .timeline import fmt_ts

KEYS = ("chapters", "key terms", "study notes", "quiz", "your question")
_H2 = re.compile(r"^##\s+(.+?)\s*$", re.M)
_YT_ID = re.compile(r"(?:v=|youtu\.be/|/shorts/|/embed/|/live/)([A-Za-z0-9_-]{11})")
_TS = r"(?:(\d{1,2}):([0-5]\d):([0-5]\d)|(\d{1,3}):([0-5]\d))"
_LINK = re.compile(r"(\[)?(?<![\d:])" + _TS + r"(?![\d:])(\])?")


@dataclass
class LectureResult:
    markdown: str
    n_parts: int
    duration_s: float | None
    truncated: bool


def split_sections(text: str) -> dict[str, str]:
    marks = list(_H2.finditer(text))
    out = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        title = re.sub(r"^[\d\.\)\s]+", "", m.group(1)).strip().lower()
        out[title] = text[m.end():end].strip()
    return out


def merge_lecture(parts: list[FastResult], truncated: bool = False) -> str:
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
            out += [f"### {label(i, p)} (unformatted)", p.text]
    if truncated:
        out.append(f"*Only the first {len(parts)} parts were analysed (length limit).*")
    return "\n\n".join(out)


def youtube_id(url: str) -> str | None:
    m = _YT_ID.search(url or "")
    return m.group(1) if m else None


def linkify(text: str, url: str) -> str:
    """Turn [MM:SS] / [H:MM:SS] into links that jump to that moment on YouTube."""
    vid = youtube_id(url)
    if not vid:
        return text
    base = f"https://www.youtube.com/watch?v={vid}&t="

    def repl(m: re.Match) -> str:
        if m.group(3) is not None:
            secs = int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))
        else:
            secs = int(m.group(5)) * 60 + int(m.group(6))
        stamp = m.group(0).strip("[]")
        link = f"[{stamp}]({base}{secs}s)"
        both = m.group(1) and m.group(m.lastindex) == "]" and m.group(0).endswith("]")
        if both:
            return link
        return (m.group(1) or "") + link + ("]" if m.group(0).endswith("]") else "")

    return _LINK.sub(repl, text)


def analyze_lecture(settings: Settings, source: str, question: str = "",
                    progress: Callable[[str], None] | None = None) -> LectureResult:
    log = progress or (lambda m: None)
    duration = _duration(source)
    total = math.ceil(duration / (settings.segment_minutes * 60)) if duration else None
    parts: list[FastResult] = []
    prior, start_min = "", 0.0

    while len(parts) < settings.max_parts:
        n = len(parts)
        tag = f"Part {n + 1}" + (f" of {total}" if total else "")
        try:
            r = analyze_fast(settings, source, question, start_min, prior, n,
                             progress=lambda m, t=tag: log(f"{t}: {m}"))
        except ValueError:                 # start is past the end of a known-length video
            break
        except RuntimeError:
            if n > 0 and not duration:     # unknown length: an error after part 1 = end of video
                break
            raise
        if not r.text.strip():
            break
        parts.append(r)
        prior = (prior + "\n" + r.text)[-5000:]
        if not r.has_more:
            break
        start_min = r.end_s / 60

    if not parts:
        raise RuntimeError("Nothing could be analysed for this video.")
    truncated = len(parts) == settings.max_parts and parts[-1].has_more
    md = merge_lecture(parts, truncated)
    if is_url(source):
        md = linkify(md, source)
    return LectureResult(md, len(parts), duration, truncated)

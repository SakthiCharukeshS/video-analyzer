from vidlens.gemini_native import FastResult
from vidlens.lecture import linkify, merge_lecture, split_sections, youtube_id
from vidlens.ratelimit import RateLimiter

URL = "https://www.youtube.com/watch?v=abcdefghijk"

SAMPLE = """## Chapters
- [00:10] Intro
## Key terms
- **Entropy**: disorder
## Study notes
- [01:00] Point
## Quiz
1. Q? A) a B) b Answer: A"""


def test_youtube_id_forms():
    assert youtube_id(URL) == "abcdefghijk"
    assert youtube_id("https://youtu.be/abcdefghijk?t=5") == "abcdefghijk"
    assert youtube_id("https://example.com/video.mp4") is None


def test_linkify_single_and_hms():
    out = linkify("[05:10] intro and [1:05:10] later", URL)
    assert "[05:10](https://www.youtube.com/watch?v=abcdefghijk&t=310s) intro" in out
    assert "&t=3910s)" in out
    assert "[[" not in out


def test_linkify_no_youtube_unchanged():
    assert linkify("[05:10] x", "https://example.com/a.mp4") == "[05:10] x"


def test_split_sections_handles_numbering():
    s = split_sections("## 1. Chapters\n- a\n## Quiz\nq")
    assert s["chapters"] == "- a" and s["quiz"] == "q"


def test_merge_single_part():
    md = merge_lecture([FastResult(SAMPLE, 0, 600, False, 600)])
    assert md.startswith("# Lecture notes")
    for h in ("## Chapters", "## Key terms", "## Study notes", "## Quiz"):
        assert h in md
    assert "### Part" not in md


def test_merge_multi_part_labels_and_truncation():
    parts = [FastResult(SAMPLE, 0, 3600, True, None), FastResult(SAMPLE, 3600, 7200, True, None)]
    md = merge_lecture(parts, truncated=True)
    assert "Part 2 (1:00:00 - 2:00:00)" in md
    assert md.count("## Chapters") == 1 and "Only the first 2 parts" in md


def test_merge_unformatted_fallback():
    md = merge_lecture([FastResult("just a blob of text", 0, 60, False, 60)])
    assert "just a blob of text" in md and "unformatted" in md


def test_rate_limiter():
    rl = RateLimiter(2, 100)
    assert rl.allow("a", 0) and rl.allow("a", 1)
    assert not rl.allow("a", 2)
    assert rl.allow("b", 2)
    assert rl.retry_after("a", 50) == 51
    assert rl.allow("a", 101)

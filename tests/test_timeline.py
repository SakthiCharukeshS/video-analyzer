from vidlens.timeline import build, chunk_text, fmt_ts, to_text
from vidlens.transcribe import Segment
from vidlens.scenes import cap_evenly


def test_fmt_ts():
    assert fmt_ts(5) == "00:05"
    assert fmt_ts(125) == "02:05"
    assert fmt_ts(3725) == "1:02:05"


def test_build_orders_and_prefers_screen_on_tie():
    segs = [Segment(10, 12, "hello"), Segment(0, 2, "intro")]
    vis = [(10, "a chart"), (5, "title slide")]
    text = to_text(build(segs, vis))
    lines = text.splitlines()
    assert lines[0].startswith("[00:00] SPEECH")
    assert lines[2].startswith("[00:10] SCREEN")
    assert lines[3].startswith("[00:10] SPEECH")


def test_chunk_keeps_lines_whole():
    text = "\n".join(f"[00:{i:02d}] SPEECH: line {i}" for i in range(50))
    chunks = chunk_text(text, max_chars=200)
    assert len(chunks) > 1
    assert "\n".join(chunks) == text


def test_cap_evenly():
    assert len(cap_evenly(list(range(100)), 10)) == 10
    assert cap_evenly([1, 2], 10) == [1, 2]

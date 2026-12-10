import os
import time

import pytest

from vidlens.housekeeping import cleanup_old
from vidlens.lecture import linkify
from vidlens.ratelimit import RateLimiter
from vidlens.security import validate_source

URL = "https://www.youtube.com/watch?v=abcdefghijk"


@pytest.mark.parametrize("u", [
    "https://www.youtube.com/watch?v=abcdefghijk",
    "https://youtu.be/abcdefghijk",
    "http://m.youtube.com/watch?v=abcdefghijk",
])
def test_allowed_links(u):
    validate_source(u)


@pytest.mark.parametrize("u", [
    "http://169.254.169.254/latest/meta-data",
    "https://youtube.com.evil.com/watch?v=abcdefghijk",
    "https://youtube.com@evil.com/x",
    "https://localhost:8080/",
    "https://example.com/video.mp4",
])
def test_blocked_links(u):
    with pytest.raises(ValueError):
        validate_source(u)


def test_file_checks(tmp_path):
    f = tmp_path / "a.mp4"
    f.write_bytes(b"x" * 2_000_000)
    validate_source(str(f), max_upload_mb=5)
    with pytest.raises(ValueError):
        validate_source(str(f), max_upload_mb=1)
    with pytest.raises(ValueError):
        validate_source(str(tmp_path / "missing.mp4"))
    with pytest.raises(ValueError):
        validate_source(r"C:\no\such\folder\x.ini")


def test_cleanup_old(tmp_path):
    old, new = tmp_path / "lecture_notes_a.md", tmp_path / "lecture_notes_b.md"
    keep = tmp_path / "other.txt"
    for p in (old, new, keep):
        p.write_text("x")
    past = time.time() - 7200
    os.utime(old, (past, past))
    os.utime(keep, (past, past))
    assert cleanup_old(tmp_path, "lecture_notes_*.md", 3600) == 1
    assert not old.exists() and new.exists() and keep.exists()


def test_refund():
    rl = RateLimiter(1, 100)
    assert rl.allow("a", 0)
    assert not rl.allow("a", 1)
    rl.refund("a")
    assert rl.allow("a", 2)


def test_linkify_range_and_list_have_no_nested_brackets():
    out = linkify("see [17:03 - 19:12] and [20:56, 24:22] and at 05:10 too", URL)
    assert "[[" not in out
    assert out.count("&t=") == 5
    assert "[17:03](https://www.youtube.com/watch?v=abcdefghijk&t=1023s) - [19:12]" in out
    assert "[05:10](https://www.youtube.com/watch?v=abcdefghijk&t=310s)" in out

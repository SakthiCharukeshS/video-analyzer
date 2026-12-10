import dataclasses

import pytest

from vidlens import lecture
from vidlens.config import Settings
from vidlens.gemini_native import FastResult

URL = "https://www.youtube.com/watch?v=abcdefghijk"
NOTES = "## Chapters\n- [00:10] Intro\n## Study notes\n- [01:00] Point"


def _settings(**kw):
    return dataclasses.replace(Settings(), api_key="test", max_parts=4, **kw)


def _patch(monkeypatch, duration, fake):
    monkeypatch.setattr(lecture, "make_client", lambda s: object())
    monkeypatch.setattr(lecture, "_duration", lambda src: duration)
    monkeypatch.setattr(lecture, "analyze_fast", fake)


def test_later_part_failure_keeps_earlier_parts(monkeypatch):
    def fake(settings, source, q, start_min, prior, n, **kw):
        if n == 1:
            raise RuntimeError("quota reached")
        return FastResult(NOTES, 0, 3600, True, 9000)

    _patch(monkeypatch, 9000, fake)
    res = lecture.analyze_lecture(_settings(), URL)
    assert res.n_parts == 1
    assert "Part 2 failed" in res.markdown and res.warning
    assert "watch?v=abcdefghijk&t=10s" in res.markdown      # links still added
    assert not res.truncated


def test_first_part_failure_raises(monkeypatch):
    def fake(*a, **kw):
        raise RuntimeError("bad key")

    _patch(monkeypatch, 600, fake)
    with pytest.raises(RuntimeError):
        lecture.analyze_lecture(_settings(), URL)


def test_unknown_length_stops_quietly_after_error(monkeypatch):
    def fake(settings, source, q, start_min, prior, n, **kw):
        if n == 1:
            raise RuntimeError("start beyond end")
        return FastResult(NOTES, 0, 3600, True, None)

    _patch(monkeypatch, None, fake)
    res = lecture.analyze_lecture(_settings(), URL)
    assert res.n_parts == 1 and res.warning is None


def test_stops_at_end_and_marks_truncation(monkeypatch):
    calls = []

    def fake(settings, source, q, start_min, prior, n, **kw):
        calls.append(start_min)
        return FastResult(NOTES, int(start_min * 60), int(start_min * 60) + 3600, True, 99999)

    _patch(monkeypatch, 99999, fake)
    res = lecture.analyze_lecture(dataclasses.replace(_settings(), max_parts=2), URL)
    assert calls == [0.0, 60.0] and res.truncated and "Only the first 2 parts" in res.markdown


def test_rejects_non_youtube_link(monkeypatch):
    _patch(monkeypatch, 600, lambda *a, **k: None)
    with pytest.raises(ValueError):
        lecture.analyze_lecture(_settings(), "https://evil.example.com/x")

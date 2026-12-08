import pytest

from vidlens.gemini_native import build_prompt, is_url, plan_segment, shift_timestamps


def test_is_url():
    assert is_url("https://youtu.be/x")
    assert not is_url(r"D:\video.mp4")


def test_shift_relative_timestamps():
    out = shift_timestamps("[05:10] intro, [10:00 – 12:30] demo", 3600)
    assert out == "[1:05:10] intro, [1:10:00 – 1:12:30] demo"


def test_shift_leaves_absolute_timestamps_alone():
    out = shift_timestamps("[65:10] intro, [70:00] demo", 3600)
    assert out == "[1:05:10] intro, [1:10:00] demo"


def test_no_shift_for_first_segment():
    text = "[00:05] hello [12:30] bye"
    assert shift_timestamps(text, 0) == text


def test_shift_ignores_non_timestamps():
    assert shift_timestamps("ratio 3.5:1 and 12:345", 600).count("3.5") == 1


def test_plan_segment_short_video():
    assert plan_segment(0, 60, 360) == (0, 360, False)


def test_plan_segment_long_video_has_more():
    assert plan_segment(0, 60, 9000) == (0, 3600, True)
    assert plan_segment(60, 60, 9000) == (3600, 7200, True)
    assert plan_segment(120, 60, 9000) == (7200, 9000, False)


def test_plan_segment_unknown_duration_assumes_more():
    assert plan_segment(0, 60, None) == (0, 3600, True)


def test_plan_segment_past_end():
    with pytest.raises(ValueError):
        plan_segment(200, 60, 3600)


def test_prompt_includes_question_and_prior():
    p = build_prompt("who is the speaker?", "earlier summary", 3600, 7200, 1)
    assert "who is the speaker?" in p and "earlier summary" in p and "part 2" in p
    assert "earlier" not in build_prompt("", "", 0, 3600, 0)


"""Scene detection and keyframe extraction (cheap alternative to every-frame vision)."""
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Keyframe:
    t: float          # timestamp in seconds
    path: Path


def detect_scene_times(video: Path, duration: float, fallback_every: float = 10.0) -> list[float]:
    """Return a representative timestamp (scene midpoint) per scene."""
    from scenedetect import ContentDetector, detect

    scenes = detect(str(video), ContentDetector(threshold=27.0))
    if len(scenes) >= 2:
        return [(s.get_seconds() + e.get_seconds()) / 2 for s, e in scenes]
    # static video (talking head, slides): sample at a fixed interval instead
    n = max(1, int(duration // fallback_every))
    return [min(duration - 0.1, i * fallback_every + 1.0) for i in range(n)]


def cap_evenly(times: list[float], limit: int) -> list[float]:
    if len(times) <= limit:
        return times
    step = len(times) / limit
    return [times[int(i * step)] for i in range(limit)]


def extract_frame(video: Path, t: float, out: Path, width: int) -> bool:
    p = subprocess.run(
        ["ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
         "-vf", f"scale={width}:-2", "-q:v", "4", str(out)],
        capture_output=True,
    )
    return p.returncode == 0 and out.exists()


def keyframes(video: Path, duration: float, job_dir: Path, max_frames: int, width: int) -> list[Keyframe]:
    times = cap_evenly(sorted(detect_scene_times(video, duration)), max_frames)
    out_dir = job_dir / "frames"
    out_dir.mkdir(exist_ok=True)
    frames = []
    for i, t in enumerate(times):
        path = out_dir / f"f{i:03d}.jpg"
        if extract_frame(video, t, path, width):
            frames.append(Keyframe(t, path))
    return frames

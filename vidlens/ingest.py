"""Get a local video file + 16 kHz mono audio from a URL or an uploaded file."""
import shutil
import subprocess
import uuid
from pathlib import Path

from .config import Settings


class IngestError(RuntimeError):
    pass


def _run(cmd: list[str]) -> None:
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise IngestError(f"{cmd[0]} failed: {p.stderr[-500:]}")


def probe_duration(path: Path) -> float:
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True,
    )
    try:
        return float(p.stdout.strip())
    except ValueError as e:
        raise IngestError("Could not read video duration (corrupt file?)") from e


def download_url(url: str, settings: Settings, job_dir: Path) -> Path:
    import yt_dlp

    opts = {
        "format": "best[height<=480]/best",
        "outtmpl": str(job_dir / "video.%(ext)s"),
        "quiet": True,
        "noplaylist": True,
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
        dur = info.get("duration") or 0
        if dur and dur > settings.max_video_seconds:
            raise IngestError(
                f"Video is {dur/60:.1f} min; limit is {settings.max_video_seconds/60:.0f} min."
            )
        try:
            ydl.download([url])
        except Exception as e:  # yt-dlp raises many types; surface a friendly hint
            raise IngestError(
                "Download failed (many sites block server IPs). "
                "Try uploading the video file instead. Details: " + str(e)[:200]
            ) from e
    files = [p for p in job_dir.glob("video.*")]
    if not files:
        raise IngestError("Download produced no file.")
    return files[0]


def prepare(source: str | Path, settings: Settings) -> tuple[Path, Path, Path]:
    """Return (video_path, audio_wav_path, job_dir) for a URL or local path."""
    job_dir = settings.workdir / uuid.uuid4().hex[:8]
    job_dir.mkdir(parents=True, exist_ok=True)

    src = str(source)
    if src.startswith(("http://", "https://")):
        video = download_url(src, settings, job_dir)
    else:
        p = Path(src)
        if not p.exists():
            raise IngestError(f"File not found: {src}")
        video = job_dir / ("video" + p.suffix)
        shutil.copy(p, video)

    dur = probe_duration(video)
    if dur > settings.max_video_seconds:
        raise IngestError(
            f"Video is {dur/60:.1f} min; limit is {settings.max_video_seconds/60:.0f} min."
        )

    audio = job_dir / "audio.wav"
    _run(["ffmpeg", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", str(audio)])
    return video, audio, job_dir

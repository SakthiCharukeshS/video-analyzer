"""Input validation: only YouTube links (blocks SSRF via yt-dlp) and size-limited files."""
from pathlib import Path
from urllib.parse import urlparse

ALLOWED_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com",
                 "youtu.be", "www.youtu.be"}


def validate_source(source: str, max_upload_mb: int = 200) -> None:
    """Raise ValueError with a user-friendly message if the source is not acceptable."""
    if source.lower().startswith(("http://", "https://")):
        host = (urlparse(source).hostname or "").lower()
        if host not in ALLOWED_HOSTS:
            raise ValueError("Only YouTube links are supported. For other sites, upload the file.")
        return
    p = Path(source)
    if not p.is_file():
        raise ValueError("File not found.")
    mb = p.stat().st_size / 1048576
    if mb > max_upload_mb:
        raise ValueError(f"File is {mb:.0f} MB; the limit is {max_upload_mb} MB.")

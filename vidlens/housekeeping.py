"""Delete old temporary files so the server disk does not fill up."""
import time
from pathlib import Path


def cleanup_old(directory, pattern: str = "*", max_age_s: int = 3600, now: float | None = None) -> int:
    now = time.time() if now is None else now
    removed = 0
    for p in Path(directory).glob(pattern):
        try:
            if p.is_file() and now - p.stat().st_mtime > max_age_s:
                p.unlink()
                removed += 1
        except OSError:
            pass
    return removed

"""Central configuration, read from environment variables (.env supported)."""
import os
from dataclasses import dataclass
from pathlib import Path

try:  # optional dependency, only for local development convenience
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


@dataclass(frozen=True)
class Settings:
    base_url: str = os.getenv("LLM_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
    api_key: str = os.getenv("LLM_API_KEY", "")
    llm_model: str = os.getenv("LLM_MODEL", "gemini-2.5-flash")
    vision_model: str = os.getenv("VISION_MODEL", "gemini-2.5-flash")
    whisper_size: str = os.getenv("WHISPER_SIZE", "base")
    max_video_seconds: int = int(os.getenv("MAX_VIDEO_SECONDS", "600"))
    max_frames: int = int(os.getenv("MAX_FRAMES", "40"))
    frame_width: int = int(os.getenv("FRAME_WIDTH", "768"))
    workdir: Path = Path(os.getenv("WORKDIR", "work"))
    # --- Fast mode (native Gemini video understanding) ---
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-3.7-flash")
    segment_minutes: int = int(os.getenv("SEGMENT_MINUTES", "60"))
    # segments longer than this use lower frame detail so they fit the context window
    max_parts: int = int(os.getenv("MAX_PARTS", "4"))                 # 4 parts = 4 hours
    rate_limit_per_hour: int = int(os.getenv("RATE_LIMIT_PER_HOUR", "3"))
    daily_cap: int = int(os.getenv("DAILY_VIDEO_CAP", "40"))          # shared-key videos per day, all visitors
    max_upload_mb: int = int(os.getenv("MAX_UPLOAD_MB", "200"))
    api_timeout_s: int = int(os.getenv("API_TIMEOUT_S", "600"))
    low_res_above_minutes: int = int(os.getenv("LOW_RES_ABOVE_MINUTES", "40"))


def get_settings() -> Settings:
    s = Settings()
    s.workdir.mkdir(parents=True, exist_ok=True)
    return s

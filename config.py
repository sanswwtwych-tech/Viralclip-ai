import os
from pathlib import Path

APP_TITLE = "ViralClip AI"
WORK_DIR = os.getenv("VIRALCLIP_WORKDIR", str(Path("/tmp") / "viralclip_ai"))
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")
FFMPEG_BINARY = os.getenv("FFMPEG_BINARY", "")

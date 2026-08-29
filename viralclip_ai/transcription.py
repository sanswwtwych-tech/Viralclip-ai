from functools import lru_cache
from typing import Any, Dict, List

from faster_whisper import WhisperModel

from .config import WHISPER_MODEL


@lru_cache(maxsize=2)
def get_model(model_name: str = WHISPER_MODEL):
    return WhisperModel(model_name, device="cpu", compute_type="int8")


def transcribe(audio_or_video: str, language: str = "auto") -> List[Dict[str, Any]]:
    model = get_model()
    lang = None if language == "auto" else language

    segments, _ = model.transcribe(
        audio_or_video,
        language=lang,
        vad_filter=True,
        word_timestamps=True,
    )

    data = []

    for seg in segments:
        text = seg.text.strip()

        if text:
            data.append({
                "start": float(seg.start),
                "end": float(seg.end),
                "text": text,
            })

    if not data:
        raise RuntimeError("Não foi possível detectar fala no vídeo.")

    return data

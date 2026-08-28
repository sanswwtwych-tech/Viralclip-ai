from pathlib import Path
from typing import Dict

from .captions import write_ass
from .media import cut_video, extract_audio, get_duration
from .scoring import rank_clips
from .transcription import transcribe


def analyze_video(video_path: str, min_len: int, max_len: int, limit: int, language: str) -> Dict:
    work = Path(video_path).parent
    audio = work / "analysis_audio.wav"
    extract_audio(video_path, str(audio))
    segments = transcribe(str(audio), language)
    duration = get_duration(video_path)
    clips = rank_clips(segments, duration, min_len, max_len, limit)
    return {"duration": duration, "segments": segments, "clips": clips}


def render_clip(source_path: str, clip: Dict, output_dir: str, style: str, burn_captions: bool = True) -> str:
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(source_path).stem
    idx = int(clip["start"])
    ass_file = None
    if burn_captions:
        ass_file = out_dir / f"{stem}_{idx}_captions.ass"
        write_ass(clip["segments"], str(ass_file), clip["start"], style)
    output = out_dir / f"{stem}_clip_{idx}_{int(clip['end']-clip['start'])}s.mp4"
    cut_video(source_path, clip["start"], clip["end"] - clip["start"], str(output), str(ass_file) if ass_file else None)
    return str(output)

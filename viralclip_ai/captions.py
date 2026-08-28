from enum import Enum
from pathlib import Path
from typing import Dict, List


class CaptionStyle(str, Enum):
    CAPCUT_BOLD = "CAPCUT_BOLD"
    CLEAN_WHITE = "CLEAN_WHITE"
    YELLOW_HOOK = "YELLOW_HOOK"
    NEON = "NEON"


STYLE_MAP = {
    CaptionStyle.CAPCUT_BOLD.value: {"font": "Arial", "size": 14, "primary": "&H00FFFFFF", "outline": "&H00000000", "outline_width": 3},
    CaptionStyle.CLEAN_WHITE.value: {"font": "Arial", "size": 13, "primary": "&H00FFFFFF", "outline": "&H00000000", "outline_width": 2},
    CaptionStyle.YELLOW_HOOK.value: {"font": "Arial", "size": 14, "primary": "&H0000FFFF", "outline": "&H00000000", "outline_width": 3},
    CaptionStyle.NEON.value: {"font": "Arial", "size": 14, "primary": "&H00FFFFFF", "outline": "&H00FF00FF", "outline_width": 3},
}


def _ass_time(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def write_ass(segments: List[Dict], output_path: str, offset: float, style_name: str) -> str:
    style = STYLE_MAP.get(style_name, STYLE_MAP[CaptionStyle.CAPCUT_BOLD.value])
    header = f"""[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Main,{style['font']},{style['size']},{style['primary']},&H00000000,{style['outline']},&H00000000,1,0,0,0,100,100,0,0,1,{style['outline_width']},0,2,60,60,220,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"""
    lines = [header]
    for seg in segments:
        start = max(0, seg["start"] - offset)
        end = max(start + 0.05, seg["end"] - offset)
        text = seg["text"].replace("{", "(").replace("}", ")").replace("\n", " ")
        lines.append(f"Dialogue: 0,{_ass_time(start)},{_ass_time(end)},Main,,0,0,0,,{text}\n")
    Path(output_path).write_text("".join(lines), encoding="utf-8")
    return output_path

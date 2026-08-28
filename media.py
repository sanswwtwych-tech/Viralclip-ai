import subprocess
from pathlib import Path
import imageio_ffmpeg


def ffmpeg_bin() -> str:
    return imageio_ffmpeg.get_ffmpeg_exe()


def get_duration(path: str) -> float:
    cmd = [ffmpeg_bin(), "-i", path, "-f", "null", "-"]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    text = proc.stderr
    import re
    matches = re.findall(r"Duration: (\d+):(\d+):(\d+\.\d+)", text)
    if not matches:
        raise RuntimeError("Não foi possível descobrir a duração do vídeo.")
    h, m, s = matches[-1]
    return int(h)*3600 + int(m)*60 + float(s)


def extract_audio(video: str, output_wav: str) -> str:
    cmd = [ffmpeg_bin(), "-y", "-i", video, "-vn", "-ac", "1", "-ar", "16000", output_wav]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return output_wav


def cut_video(video: str, start: float, duration: float, output: str, ass_file: str | None = None) -> str:
    vf = []
    if ass_file:
        escaped = ass_file.replace("\\", "\\\\").replace(":", "\\:")
        vf.append(f"ass='{escaped}'")
    cmd = [ffmpeg_bin(), "-y", "-ss", str(start), "-i", video, "-t", str(duration), "-map", "0:v:0", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k"]
    if vf:
        cmd += ["-vf", ",".join(vf)]
    cmd += [output]
    subprocess.run(cmd, check=True)
    return output

from pathlib import Path
import yt_dlp


def download_from_url(url: str, work_dir: str) -> str:
    out_dir = Path(work_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    template = str(out_dir / "url_source.%(ext)s")
    opts = {
        "outtmpl": template,
        "format": "bestvideo[ext=mp4]+bestaudio/best[ext=mp4]/best",
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        requested = Path(ydl.prepare_filename(info))
        mp4 = requested.with_suffix(".mp4")
        if mp4.exists():
            return str(mp4)
        if requested.exists():
            return str(requested)
        candidates = sorted(out_dir.glob("url_source.*"), key=lambda p: p.stat().st_mtime, reverse=True)
        if candidates:
            return str(candidates[0])
    raise FileNotFoundError("O vídeo foi baixado, mas o arquivo final não foi localizado.")

import subprocess
import os
from pathlib import Path

def download_transcript(url, output_dir, index):
    """Downloads auto-generated subs (Hindi/English)"""
    try:
        filename = os.path.join(output_dir, f"vid_{index}")
        
        cmd = [
            "yt-dlp",
            "--write-auto-subs",
            "--write-subs",
            "--sub-langs", "hi,en",     # Prefer Hindi, accept English
            "--skip-download",          # Do NOT download the video (saves data/storage)
            "--convert-subs", "srt",
            "--output", filename,
            url
        ]
        
        # Run silently (stdout to DEVNULL)
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        
        # Find the file (yt-dlp adds language codes to filename)
        files = list(Path(output_dir).glob(f"vid_{index}*.srt"))
        return str(files[0]) if files else None
        
    except Exception:
        return None
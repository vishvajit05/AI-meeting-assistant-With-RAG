import subprocess
from pathlib import Path

def extract(src: Path, out: Path) -> Path:
    """Any audio/video file -> 16 kHz mono 16-bit WAV."""
    cmd = ["ffmpeg", "-y", "-i", str(src), "-vn", "-ac", "1", "-ar", "16000",
           "-c:a", "pcm_s16le", str(out)]
    result = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if result.returncode:
        raise RuntimeError("FFmpeg failed: " + result.stderr[-400:])
    return out

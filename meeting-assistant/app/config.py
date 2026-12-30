"""Settings. Override any of these with environment variables."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ASR_MODEL = os.getenv("ASR_MODEL", "large-v3-turbo")  # use "small" for quick tests
DEVICE = os.getenv("DEVICE", "cpu")                   # or "cuda"
COMPUTE = os.getenv("COMPUTE", "int8")
DIAR_MODEL = os.getenv("DIAR_MODEL", "pyannote/speaker-diarization-community-1")
HF_TOKEN = os.getenv("HF_TOKEN")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen3.5:4b")
EMBED_MODEL = os.getenv("EMBED_MODEL", "intfloat/multilingual-e5-small")
PDF_FONT = os.getenv("PDF_FONT", str(ROOT / "fonts" / "NotoSansDevanagari-Regular.ttf"))

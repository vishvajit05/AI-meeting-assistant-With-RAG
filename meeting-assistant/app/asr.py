import gc
from . import config

def transcribe(wav, language=None) -> list[dict]:
    """language=None detects per segment, which suits mixed speech."""
    from faster_whisper import WhisperModel
    model = WhisperModel(config.ASR_MODEL, device=config.DEVICE, compute_type=config.COMPUTE)
    segments, _ = model.transcribe(
        str(wav), task="transcribe", language=language, multilingual=language is None,
        vad_filter=True, condition_on_previous_text=False)
    rows = [{"start": s.start, "end": s.end, "speaker": "Unknown", "text": s.text.strip()}
            for s in segments if s.text.strip()]
    del model
    gc.collect()  # free memory before the next model
    return rows

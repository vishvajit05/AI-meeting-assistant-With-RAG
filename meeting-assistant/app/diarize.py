import gc, wave
from . import config

def diarize(wav) -> list[tuple]:
    """Returns (start, end, label) turns."""
    import numpy as np
    import torch
    from pyannote.audio import Pipeline
    pipe = Pipeline.from_pretrained(config.DIAR_MODEL, token=config.HF_TOKEN)
    pipe.to(torch.device(config.DEVICE))
    with wave.open(str(wav)) as f:
        audio = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype("float32") / 32768
    output = pipe({"waveform": torch.from_numpy(audio)[None], "sample_rate": 16000})
    turns = [(t.start, t.end, spk) for t, spk in output.exclusive_speaker_diarization]
    del pipe
    gc.collect()
    return turns

def assign_speakers(segments, turns):
    """Give each segment the speaker who overlaps it the most."""
    names = {}
    for seg in segments:
        overlap = {}
        for start, end, label in turns:
            shared = min(end, seg["end"]) - max(start, seg["start"])
            if shared > 0:
                overlap[label] = overlap.get(label, 0) + shared
        if overlap:
            best = max(overlap, key=overlap.get)
            seg["speaker"] = names.setdefault(best, f"Speaker {len(names) + 1}")
    return segments

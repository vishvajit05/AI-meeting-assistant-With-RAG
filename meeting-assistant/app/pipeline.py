import shutil, uuid
from datetime import date, datetime
from pathlib import Path
from . import asr, audio, config, deadlines, diarize, insights, rag, store

def analyse(m, say=print):
    """Summary, deadlines and search index. Safe to run again."""
    day = date.fromisoformat(m["date"]) if m["date"] else None
    m["deadlines"] = [{**d, "speaker": s["speaker"], "time": s["start"], "quote": s["text"]}
                      for s in m["segments"] for d in deadlines.find(s["text"], day)]
    m.pop("warning", None)
    errors = []
    try:
        say("Writing summary, decisions and action items")
        m.update(insights.analyse(m["segments"], day))
    except Exception as e:
        errors.append(f"LLM step failed (is Ollama running?): {e}")
    try:
        say("Building search index")
        rag.index(m)
    except Exception as e:
        errors.append(f"Search index failed: {e}")
    if errors:
        m["warning"] = " | ".join(errors)
    store.save(m)
    return m

def process(src: Path, title: str, meeting_date: str | None, language=None, say=print):
    meeting_id = datetime.now().strftime("%Y%m%d%H%M%S") + uuid.uuid4().hex[:4]
    work = config.DATA / "audio"
    work.mkdir(parents=True, exist_ok=True)
    say("Extracting audio")
    wav = audio.extract(src, work / f"{meeting_id}.wav")
    say("Transcribing")
    segments = asr.transcribe(wav, language)
    if not segments:
        raise RuntimeError("No speech was found in this recording.")
    note = None
    try:
        say("Separating speakers")
        diarize.assign_speakers(segments, diarize.diarize(wav))
    except Exception as e:
        note = f"Speaker separation failed: {e}"
    m = {"id": meeting_id, "title": title, "date": meeting_date, "segments": segments,
         "speaker_note": note, "summary": "", "decisions": [], "actions": []}
    store.save(m)  # keep the transcript even if later steps fail
    return analyse(m, say)

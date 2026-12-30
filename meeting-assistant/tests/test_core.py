from datetime import date
from app import deadlines, diarize, store

DAY = date(2026, 12, 27)  # a Sunday

def first(text, day=DAY):
    return deadlines.find(text, day)[0]["date"]

def test_three_languages():
    assert first("आपण website Friday पर्यंत complete करू.") == "2027-01-01"
    assert first("शुक्रवारपर्यंत करा") == "2027-01-01"
    assert first("मी आज करतो") == "2026-12-27"
    assert first("उद्या करू") == "2026-12-28"
    assert first("शनिवार तक भेजो") == "2027-01-02"

def test_ambiguous_stays_unresolved():
    assert first("कल भेजूंगा") is None
    assert first("finish next week") is None
    assert first("by Friday", None) is None
    assert deadlines.find("कलम वाचा") == []

def test_speakers_and_rename():
    segs = [{"start": 0, "end": 4, "speaker": "Unknown", "text": "hi"}]
    diarize.assign_speakers(segs, [(0, 1, "B"), (1, 4, "A")])
    assert segs[0]["speaker"] == "Speaker 1"
    data = store.rename({"a": ["Speaker 1", "Speaker 10"]}, "Speaker 1", "Rahul")
    assert data == {"a": ["Rahul", "Speaker 10"]}

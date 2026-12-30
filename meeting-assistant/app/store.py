import json, re
from . import config

FOLDER = config.DATA / "meetings"

def save(m):
    FOLDER.mkdir(parents=True, exist_ok=True)
    (FOLDER / f"{m['id']}.json").write_text(json.dumps(m, ensure_ascii=False, indent=2), "utf-8")

def load(meeting_id):
    return json.loads((FOLDER / f"{meeting_id}.json").read_text("utf-8"))

def saved():
    return [load(p.stem) for p in sorted(FOLDER.glob("*.json"), reverse=True)]

def rename(m, old, new):
    """Rename a speaker everywhere. 'Speaker 1' must not match 'Speaker 10'."""
    pattern = re.compile(re.escape(old) + r"(?!\d)")
    def walk(x):
        if isinstance(x, str):
            return pattern.sub(lambda _: new, x)
        if isinstance(x, list):
            return [walk(v) for v in x]
        if isinstance(x, dict):
            return {k: walk(v) for k, v in x.items()}
        return x
    return walk(m)

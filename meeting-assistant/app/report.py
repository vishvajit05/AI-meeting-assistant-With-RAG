import io
from pathlib import Path
from xml.sax.saxutils import escape
from . import config

def clock(seconds):
    return f"{int(seconds // 60):02d}:{int(seconds % 60):02d}"

def to_text(m) -> str:
    lines = [m["title"], f"Meeting date: {m['date'] or 'not given'}", "",
             "SUMMARY", m.get("summary") or "Not available", "", "DECISIONS"]
    lines += [f"- [{d['status']}] {d['text']} ({clock(d['time'])})" for d in m["decisions"]]
    lines += ["", "ACTION ITEMS"]
    lines += [f"- {a['person']}: {a['task']} | Deadline: {a['deadline'] or 'none'}" for a in m["actions"]]
    lines += ["", "DEADLINES"]
    lines += [f"- {d['expression']} ({d['date'] or 'date not resolved'}): {d['quote']}"
              for d in m.get("deadlines", [])]
    lines += ["", "TRANSCRIPT"]
    lines += [f"{clock(s['start'])} {s['speaker']}: {s['text']}" for s in m["segments"]]
    return "\n".join(lines)

def to_pdf(m) -> bytes:
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Paragraph, SimpleDocTemplate
    if not Path(config.PDF_FONT).exists():
        raise FileNotFoundError("Add a Devanagari font file (see README) to export PDF.")
    pdfmetrics.registerFont(TTFont("Deva", config.PDF_FONT))
    style = ParagraphStyle("body", fontName="Deva", fontSize=10, leading=16, shaping=1)
    buffer = io.BytesIO()
    SimpleDocTemplate(buffer).build(
        [Paragraph(escape(line) or "&nbsp;", style) for line in to_text(m).split("\n")])
    return buffer.getvalue()

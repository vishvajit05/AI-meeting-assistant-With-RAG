import html
import tempfile
from pathlib import Path
import streamlit as st
from app import pipeline, rag, report, store

st.set_page_config(
    page_title="Meeting Assistant",
    page_icon="🔴",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Black + Red Theme (Obsidian / Crimson Studio)
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

        :root {
            --bg-void: #070709;
            --bg-panel: #0e0f13;
            --bg-elevated: #15171e;
            --border-subtle: #242631;
            --border-crimson: rgba(229, 9, 20, 0.55);
            --crimson: #e50914;
            --crimson-bright: #ff2a36;
            --crimson-dim: rgba(229, 9, 20, 0.14);
            --text-primary: #f5f5f7;
            --text-muted: #9ca0ad;
        }

        html, body, [class*="stApp"] {
            background-color: var(--bg-void) !important;
            color: var(--text-primary) !important;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        [data-testid="stAppViewContainer"] > .main {
            background:
                radial-gradient(ellipse 80% 30% at 50% -5%, rgba(229, 9, 20, 0.18), transparent 70%),
                var(--bg-void);
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0c0d11 0%, #070709 100%) !important;
            border-right: 1px solid var(--border-subtle) !important;
        }

        .hero-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            padding: 1.2rem 1.5rem;
            margin-bottom: 1.15rem;
            border-radius: 14px;
            background: linear-gradient(135deg, #13141a 0%, #0b0b0e 65%, rgba(229, 9, 20, 0.14) 100%);
            border: 1px solid var(--border-subtle);
            border-left: 4px solid var(--crimson);
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55);
        }
        .hero-title {
            margin: 0;
            font-size: 1.7rem;
            font-weight: 800;
            letter-spacing: -0.03em;
            color: var(--text-primary);
        }
        .hero-title span {
            color: var(--crimson-bright);
        }
        .hero-sub {
            margin: 0.2rem 0 0;
            font-size: 0.87rem;
            color: var(--text-muted);
        }
        .live-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.35rem 0.75rem;
            border-radius: 999px;
            background: var(--crimson-dim);
            border: 1px solid var(--border-crimson);
            color: #ff6b72;
            font-size: 0.74rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            white-space: nowrap;
        }
        .live-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: var(--crimson-bright);
            box-shadow: 0 0 10px var(--crimson-bright);
        }

        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.8rem;
            margin-bottom: 1.15rem;
        }
        @media (max-width: 900px) {
            .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        }
        .kpi-card {
            background: var(--bg-panel);
            border: 1px solid var(--border-subtle);
            border-radius: 12px;
            padding: 0.9rem 1rem;
        }
        .kpi-card:hover {
            border-color: var(--border-crimson);
        }
        .kpi-label {
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--text-muted);
            font-weight: 600;
        }
        .kpi-value {
            margin-top: 0.25rem;
            font-size: 1.45rem;
            font-weight: 700;
            color: var(--text-primary);
            font-variant-numeric: tabular-nums;
        }
        .kpi-card.accent .kpi-value {
            color: var(--crimson-bright);
        }

        .seg-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.7rem;
            align-items: baseline;
            padding: 0.72rem 1rem;
            margin-bottom: 0.45rem;
            border-radius: 10px;
            background: var(--bg-panel);
            border: 1px solid #1b1c24;
            border-left: 3px solid rgba(229, 9, 20, 0.55);
        }
        .seg-row:hover {
            border-color: var(--border-crimson);
            background: var(--bg-elevated);
        }
        .seg-time {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.78rem;
            color: #ff6b72;
            background: var(--crimson-dim);
            padding: 0.15rem 0.45rem;
            border-radius: 6px;
            white-space: nowrap;
        }
        .seg-badge {
            font-size: 0.78rem;
            font-weight: 700;
            padding: 0.15rem 0.55rem;
            border-radius: 999px;
            border: 1px solid rgba(229, 9, 20, 0.35);
            white-space: nowrap;
        }
        .seg-text {
            color: #d6d8e0;
            line-height: 1.55;
            flex: 1 1 280px;
        }

        .surface-card {
            background: var(--bg-panel);
            border: 1px solid var(--border-subtle);
            border-radius: 12px;
            padding: 1.2rem 1.35rem;
            line-height: 1.65;
            color: #e6e7ee;
        }
        .answer-card {
            background: linear-gradient(180deg, rgba(229, 9, 20, 0.11) 0%, var(--bg-panel) 100%);
            border: 1px solid var(--border-crimson);
            border-radius: 12px;
            padding: 1.15rem 1.3rem;
            margin: 0.75rem 0 1rem;
            line-height: 1.65;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 0.35rem;
            background: var(--bg-panel);
            padding: 0.35rem;
            border-radius: 12px;
            border: 1px solid var(--border-subtle);
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px;
            color: var(--text-muted) !important;
            font-weight: 600;
            padding: 0.5rem 0.9rem;
        }
        .stTabs [aria-selected="true"] {
            background: var(--crimson) !important;
            color: #ffffff !important;
        }
        .stTabs [data-baseweb="tab-highlight"] {
            display: none !important;
        }

        .stButton > button,
        .stDownloadButton > button {
            background: linear-gradient(135deg, var(--crimson) 0%, #9e050d 100%) !important;
            color: #ffffff !important;
            border: 1px solid rgba(255, 75, 85, 0.45) !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
        }
        .stButton > button:hover:not(:disabled),
        .stDownloadButton > button:hover:not(:disabled) {
            box-shadow: 0 6px 20px rgba(229, 9, 20, 0.42) !important;
        }
        .stButton > button:disabled {
            background: #1a1b22 !important;
            border-color: var(--border-subtle) !important;
            color: #6b6f7b !important;
        }

        [data-baseweb="input"] > div,
        [data-baseweb="select"] > div,
        [data-testid="stFileUploaderDropzone"] {
            background-color: var(--bg-panel) !important;
            border-color: var(--border-subtle) !important;
            border-radius: 10px !important;
        }

        [data-testid="stExpander"],
        [data-testid="stDataFrame"] {
            border: 1px solid var(--border-subtle) !important;
            border-radius: 12px !important;
            background: var(--bg-panel) !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

SPEAKER_PALETTE = [
    ("rgba(229, 9, 20, 0.22)", "#ff8a90"),
    ("rgba(158, 5, 13, 0.30)", "#ffd0d3"),
    ("rgba(255, 255, 255, 0.08)", "#f5f5f7"),
    ("rgba(190, 24, 34, 0.20)", "#ffa6ab"),
    ("rgba(110, 14, 20, 0.34)", "#f8f3f3"),
]


def speaker_style(name: str, speakers: list[str]) -> tuple[str, str]:
    idx = speakers.index(name) if name in speakers else 0
    return SPEAKER_PALETTE[idx % len(SPEAKER_PALETTE)]


# ---------------------------------------------------------------------------
# Hero Header
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero-bar">
        <div>
            <h1 class="hero-title">Meeting <span>Assistant</span></h1>
            <p class="hero-sub">Diarized transcripts, decisions, action items, deadlines, and RAG Q&amp;A</p>
        </div>
        <div class="live-pill"><span class="live-dot"></span>Crimson Studio</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Sidebar: New Recording
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("New recording")
    upload = st.file_uploader(
        "Audio or video",
        type=["mp3", "wav", "m4a", "mp4", "mkv", "webm", "mov"],
    )
    title = st.text_input("Title", "Team meeting")
    day = st.date_input("Meeting date (leave empty if unknown)", value=None)
    lang = st.selectbox("Spoken language", ["Mixed (detect)", "en", "hi", "mr"])

    if st.button("Process recording", disabled=upload is None, use_container_width=True):
        with st.status("Processing", expanded=True) as status, tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / ("input" + Path(upload.name).suffix)
            src.write_bytes(upload.getbuffer())
            try:
                m = pipeline.process(
                    src,
                    title,
                    day.isoformat() if day else None,
                    None if lang.startswith("Mixed") else lang,
                    st.write,
                )
                st.session_state.current = m["id"]
                status.update(label="Done", state="complete")
            except Exception as e:
                status.update(label="Failed", state="error")
                st.error(str(e))

# ---------------------------------------------------------------------------
# Meeting Selector & KPI Strip
# ---------------------------------------------------------------------------
meetings = {m["id"]: m for m in store.saved()}
if not meetings:
    st.info("Upload a recording in the sidebar to begin.")
    st.stop()

ids = list(meetings)
current = st.session_state.get("current")

selector_col, action_col = st.columns([4, 1], vertical_alignment="bottom")
with selector_col:
    mid = st.selectbox(
        "Meeting",
        ids,
        index=ids.index(current) if current in ids else 0,
        format_func=lambda i: f"{meetings[i]['title']} ({i[:8]})",
    )
m = meetings[mid]

with action_col:
    if st.button("Run analysis again", use_container_width=True):
        with st.spinner("Analysing"):
            pipeline.analyse(m)
        st.rerun()

for note in (m.get("speaker_note"), m.get("warning")):
    if note:
        st.warning(note)

segments = m.get("segments") or []
speakers = sorted({s.get("speaker", "Unknown") for s in segments})
decisions_count = len(m.get("decisions") or [])
actions_count = len(m.get("actions") or [])
deadlines_count = len(m.get("deadlines") or [])

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Speakers</div>
            <div class="kpi-value">{len(speakers)}</div>
        </div>
        <div class="kpi-card accent">
            <div class="kpi-label">Decisions</div>
            <div class="kpi-value">{decisions_count}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Action Items</div>
            <div class="kpi-value">{actions_count}</div>
        </div>
        <div class="kpi-card accent">
            <div class="kpi-label">Deadlines</div>
            <div class="kpi-value">{deadlines_count}</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Workspace Tabs
# ---------------------------------------------------------------------------
tabs = st.tabs(
    ["Transcript", "Summary", "Decisions", "Action items", "Deadlines", "Ask", "Export"]
)

with tabs[0]:
    if speakers:
        who = st.multiselect("Show speakers", speakers, speakers)
        for s in segments:
            spk = s.get("speaker", "Unknown")
            if spk in who:
                ts = html.escape(str(report.clock(s["start"])))
                bg, fg = speaker_style(spk, speakers)
                spk_html = html.escape(spk)
                txt_html = html.escape(s.get("text", ""))
                st.markdown(
                    f"""
                    <div class="seg-row">
                        <span class="seg-time">{ts}</span>
                        <span class="seg-badge" style="background:{bg};color:{fg};">{spk_html}</span>
                        <span class="seg-text">{txt_html}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        with st.expander("Rename a speaker"):
            old = st.selectbox("Speaker", speakers)
            new = st.text_input("New name").strip()
            if st.button("Rename", disabled=not new):
                renamed = store.rename(m, old, new)
                store.save(renamed)
                try:
                    rag.index(renamed)
                except Exception as e:
                    st.error(str(e))
                st.rerun()
    else:
        st.info("No transcript segments available.")

with tabs[1]:
    summary = m.get("summary")
    if summary:
        st.markdown(
            f'<div class="surface-card">{html.escape(summary).replace(chr(10), "<br>")}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.write("No summary yet.")

for tab, key, columns in [
    (tabs[2], "decisions", ["status", "text", "time", "quote"]),
    (tabs[3], "actions", ["person", "task", "deadline", "quote"]),
    (tabs[4], "deadlines", ["expression", "date", "speaker", "quote"]),
]:
    with tab:
        rows = [
            {c: (report.clock(r[c]) if c == "time" and r.get(c) is not None else r.get(c)) for c in columns}
            for r in (m.get(key) or [])
        ]
        if rows:
            st.dataframe(rows, hide_index=True, use_container_width=True)
        else:
            st.write("None found.")

with tabs[5]:
    question = st.text_input("Question about this meeting")
    if st.button("Ask", disabled=not question):
        try:
            answer, sources = rag.ask(m, question)
            st.markdown(
                f'<div class="answer-card">{html.escape(answer).replace(chr(10), "<br>")}</div>',
                unsafe_allow_html=True,
            )
            for doc, meta in sources:
                with st.expander(f"Source {report.clock(meta['start'])} to {report.clock(meta['end'])}"):
                    st.text(doc)
        except Exception as e:
            st.error(f"Could not answer. Check Ollama, then run analysis again. ({e})")

with tabs[6]:
    col_txt, col_pdf = st.columns(2)
    with col_txt:
        st.download_button("Download TXT", report.to_text(m), f"{mid}.txt", use_container_width=True)
    with col_pdf:
        try:
            st.download_button(
                "Download PDF",
                report.to_pdf(m),
                f"{mid}.pdf",
                "application/pdf",
                use_container_width=True,
            )
        except Exception as e:
            st.info(str(e))

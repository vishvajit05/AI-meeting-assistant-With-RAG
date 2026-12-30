"""Read-only online demo. Runs no AI models."""
import os
import psycopg
import streamlit as st

url = os.environ.get("DATABASE_URL") or st.secrets["DATABASE_URL"]
st.title("Meeting Assistant: demo results")
try:
    with psycopg.connect(url) as con:
        rows = con.execute("SELECT data FROM published_meetings ORDER BY id DESC").fetchall()
except psycopg.errors.UndefinedTable:
    rows = []
if not rows:
    st.info("No meetings published yet.")
    st.stop()
meetings = [r[0] for r in rows]
m = meetings[st.selectbox("Meeting", range(len(meetings)), format_func=lambda i: meetings[i]["title"])]
st.subheader("Summary")
st.write(m.get("summary") or "Not available.")
for heading, key in [("Decisions", "decisions"), ("Action items", "actions")]:
    st.subheader(heading)
    if m.get(key):
        st.dataframe(m[key], hide_index=True)
    else:
        st.write("None found.")
st.subheader("Transcript")
query = st.text_input("Search")
for s in m["segments"]:
    if query.lower() in s["text"].lower():
        st.write(f"**{s['speaker']}:** {s['text']}")

# AI-Powered Multilingual Meeting Assistant with RAG

## Folders
    app/            audio, asr, diarize, deadlines, insights, rag, report, store, pipeline, publish
    dashboard.py    full local application
    web/            online read-only viewer
    tests/          tests for the rule-based parts
    data/           recordings and results (never pushed to Git)

## Setup (Windows PowerShell, Python 3.11)
    winget install Gyan.FFmpeg
    winget install Ollama.Ollama
    # reopen the terminal, then in this folder:
    py -3.11 -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    ollama pull qwen3.5:4b

Speaker separation (once): accept the terms on the Hugging Face page of
`pyannote/speaker-diarization-community-1`, create a read token, then `$env:HF_TOKEN="hf_..."`.

PDF export: download Noto Sans Devanagari (Google Fonts) and put
`NotoSansDevanagari-Regular.ttf` in a `fonts` folder.

## Run
    python -m pytest
    streamlit run dashboard.py

On a slow or 8 GB machine start with `$env:ASR_MODEL="small"` and a 2-5 minute clip.

## Deploy the viewer (sample data only)
1. Create a free database at neon.com and copy the connection string.
2. `$env:DATABASE_URL="..."`, then `python -m app.publish` (lists ids) and `python -m app.publish <id>`.
3. Push this folder to GitHub.
4. At share.streamlit.io create an app with file `web/viewer.py` and add the secret `DATABASE_URL = "..."`.

Render instead: build `pip install -r web/requirements.txt`, start
`streamlit run web/viewer.py --server.port $PORT --server.address 0.0.0.0`, and set `DATABASE_URL`.

## Offline check
Process one meeting online first so models download. Then disconnect, set
`$env:HF_HUB_OFFLINE="1"` and repeat. Claim "offline" only if this passes.

## Limitations
- Marathi and code-mixed accuracy is unmeasured. Compare models on your own clips.
- LLM decisions and tasks can be wrong or missed. Check the quoted line.
- Speaker labels identify voices, not people.
- A Marathi/Hindi transcript name and an English spelling may not match, giving "Unassigned".
- Check each model's license before any non-academic use.

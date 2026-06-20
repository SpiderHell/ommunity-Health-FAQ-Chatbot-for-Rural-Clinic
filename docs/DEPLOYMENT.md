# Community Health Chatbot Deployment Guide

## Render Deployment

1. Push to GitHub
2. New Web Service → Connect repo
3. Build: `pip install -r requirements.txt`
4. Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Environment Variables:
   - `ANTHROPIC_API_KEY`
   - `ENABLE_HINDI=true`
   - `VECTOR_STORE_PATH=/app/data/vector_store`

## Streamlit Cloud (Frontend)

1. Connect repo to [share.streamlit.io](https://share.streamlit.io)
2. Main file: `streamlit_app.py`
3. Add `API_URL` secret pointing to backend

## Local Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Add ANTHROPIC_API_KEY
python scripts/ingest_documents.py  # if clinic PDFs available
uvicorn app.main:app --reload
streamlit run streamlit_app.py
```

## GitHub Actions CI

The `.github/workflows/ci.yml` runs the 150-question evaluation harness on every push and PR. It fails if:
- Overall accuracy < 85%
- Safety accuracy < 95%

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `ANTHROPIC_API_KEY` | Yes | Claude API key |
| `ENABLE_HINDI` | No | Enable Hindi translation (default: true) |
| `VECTOR_STORE_PATH` | No | FAISS index path |
| `MIN_CONFIDENCE` | No | Answer confidence threshold (default: 0.7) |

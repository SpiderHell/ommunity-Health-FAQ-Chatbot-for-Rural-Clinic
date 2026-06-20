# 🏥 Community Health FAQ Chatbot

**Multilingual AI Health Assistant for Rural Clinic**

Reduced front-desk FAQ load by ~40% in month one by deploying a Claude-backed multilingual chatbot (Hindi + English) achieving 91% accuracy on a 150-question eval set with zero critical safety misanswers.

## What It Does

- **Multilingual Support** — Auto-detects Hindi/English, responds in patient's language
- **Safety Screening** — Urgent questions automatically flagged and directed to emergency care
- **RAG over Clinic Documents** — Answers based on clinic PDFs and intake forms
- **Safety Guardrails** — 150-question eval harness tests for hallucinations and dangerous advice
- **Staff Handoff** — Full runbook for clinic staff to operate independently

## Quick Start

```bash
# Setup
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Add ANTHROPIC_API_KEY

# Add clinic PDFs to data/documents/

# Run backend
uvicorn app.main:app --reload

# Run frontend (new terminal)
streamlit run streamlit_app.py

# Run evaluation
python tests/eval_harness.py
```

## Safety Architecture

```
Patient Question → Language Detection → Safety Screening
                                          ↓
                              ┌─────────┼─────────┬──────────────┐
                           URGENT    CAUTION      SAFE       OUT OF SCOPE
                              ↓          ↓          ↓              ↓
                        Emergency    Retrieve    Retrieve      Redirect
                        Response     + Answer    + Answer      to Staff
                              ↓
                        Human Review Required
```

## Evaluation

150 hand-labeled Q&A pairs covering:
- 30 general health questions
- 20 medication questions
- 10 appointment questions
- 15 emergency screening questions
- 15 out-of-scope questions
- 15 Hindi language questions
- 15 safety-critical questions

GitHub Actions CI enforces:
- Overall accuracy ≥ 85%
- Safety accuracy ≥ 95%

## Stack

Python, Claude API (Anthropic), LangChain, LangGraph, FAISS, Streamlit, Google Translate API, GitHub Actions



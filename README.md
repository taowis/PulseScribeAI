# PulseScribeAI (Prototype)

*Ambient AI Scribe/Assistant for clinicians — product‑style demo repo.*  
**Author**: **Kaitao Lai** (University of Sydney)

> ⚠️ Prototype for research/demo only. Not medical advice. Do **not** upload real PHI/PII.

## Highlights
- **Ambient Scribing**: Audio upload or pasted transcript → **structured note JSON** → **SOAP** / **GP Letter**.
- **Modular Providers**: LLM (**OpenAI/Mock**) + STT (**OpenAI Whisper/Mock**).
- **Templates**: Jinja2 for SOAP & GP letter.
- **Codes & Tasks (Demo)**: ICD‑10/SNOMED suggestions via local terminology samples **with audit logs**.
- **Exports**: **DOCX** and **PDF** (reportlab) downloads.
- **Mic Recording + (Beta) Diarization**: Browser mic capture (WebRTC) and simple VAD‑based speaker splits.
- **DevEx**: Streamlit UI + CLI, unit tests, **Dockerfile**, **GitHub Actions (pytest + docker build)**.

## Quickstart (Local)
```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -U pip
pip install -e ".[dev]"
# Optional cloud keys
export OPENAI_API_KEY="sk-..."
# UI
streamlit run app/streamlit_app.py
# CLI
python scripts/run_cli.py --input sample_data/visit1_transcript.txt --out out/ --include-codes --export-docx --export-pdf
```

## Docker
```bash
docker build -t pulsescribeai:latest .
docker run --rm -p 8501:8501 -e OPENAI_API_KEY=$OPENAI_API_KEY pulsescribeai:latest
# open http://localhost:8501
```

## GitHub Actions
A CI workflow runs **pytest** and **docker build** on push/PR. See `.github/workflows/ci.yml`.

## Notes on Terminology
- Repo ships **sample** CSVs for ICD‑10 & SNOMED terms to demonstrate mapping and **audit logging**.
- Real SNOMED CT requires a license; replace samples with your licensed full tables and mappings before any real use.

## Roadmap
- True diarization with pretrained models (pyannote) as optional extra
- JSON Schema validation for note JSON
- EHR copy/paste helpers (Epic/Cerner variants)
- Policy‑aware RAG (RACGP/NSW Health)

---
Made for showcasing the clinician AI assistant experience.

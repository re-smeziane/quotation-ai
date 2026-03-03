# Quotation AI

> Intelligent Quote Line Extraction Agent — extract structured data from any supplier quotation.

## Stack

- **FastAPI** — REST API + Web UI
- **Pydantic AI** — LLM agent with typed structured outputs
- **Multi-provider LLM** — Groq, OpenAI, Anthropic (switch via env var)
- **Docker** — containerized, ready for VPS deployment

---

## Quick Start

### 1. Clone & configure

```bash
git clone https://github.com/re-smeziane/quotation-ai.git
cd quotation-ai
cp .env.example .env
# Edit .env — set LLM_PROVIDER, your API key, and API_KEYS
```

### 2. Run with Docker

```bash
docker compose up -d --build
```

### 3. Verify

```bash
curl http://localhost:8000/health
```

---

## Switching LLM Provider

Edit `.env` — no code change needed:

```env
LLM_PROVIDER=groq       # or: openai | anthropic
GROQ_API_KEY=gsk_...    # only the active provider's key is required
```

---

## API Usage

### Authentication

All endpoints (except `/health`) require:

```
X-API-Key: your-key
```

### Extract Quote Lines

```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "X-API-Key: your-key" \
  -F "file=@devis.pdf" \
  -F "webhook_url=https://your-system.com/callback"  # optional
```

**Response:**

```json
{
  "id": "550e8400-...",
  "filename": "devis.pdf",
  "provider": "groq",
  "model": "meta-llama/llama-4-scout-17b-16e-instruct",
  "columns": ["Reference", "Description", "Qty", "Unit Price", "Total"],
  "rows": [
    ["SW-001", "Cisco Catalyst 9200L", "2", "4800.00", "9600.00"]
  ],
  "totals": {
    "subtotal": 9600.00,
    "tax": null,
    "grand_total": 9600.00,
    "currency": "EUR"
  },
  "confidence_score": 91,
  "assessment": "Reliable extraction. All columns clearly identified.",
  "warnings": [],
  "page_count": 2,
  "extracted_at": "2026-03-03T10:00:00Z"
}
```

### Export to Excel / CSV

```bash
# Excel
curl -H "X-API-Key: your-key" \
  "http://localhost:8000/api/v1/export/{id}?format=xlsx" \
  -o quotation.xlsx

# CSV
curl -H "X-API-Key: your-key" \
  "http://localhost:8000/api/v1/export/{id}?format=csv" \
  -o quotation.csv
```

### Health Check

```bash
curl http://localhost:8000/health
```

---

## Webhook

If `webhook_url` is provided, the full result is POSTed asynchronously after extraction:

- **Header:** `X-QuotationAI-Signature: sha256=<hmac>`
- **Retries:** 3 attempts (delays: 2s, 8s)
- **Timeout:** 10s per attempt

Verify the signature with `WEBHOOK_SECRET` from your `.env`.

---

## Web UI

Navigate to `http://localhost:8000` for the drag-and-drop interface.

Interactive API docs: `http://localhost:8000/docs`

---

## Development

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install deps
uv venv && uv pip install -e ".[dev]"

# Run dev server
uvicorn app.main:app --reload

# Tests
pytest tests/
```

---

## Project Structure

```
app/
├── main.py              # FastAPI app factory
├── config.py            # Settings (env-driven)
├── api/
│   ├── deps.py          # API key auth
│   └── routes/
│       ├── analyze.py   # POST /api/v1/analyze
│       ├── export.py    # GET  /api/v1/export/{id}
│       └── health.py    # GET  /health
├── core/
│   ├── extractor.py     # PDF/Excel/Word → text
│   ├── agent.py         # Pydantic AI agent
│   ├── webhook.py       # Async webhook dispatcher
│   ├── exporter.py      # Excel/CSV export
│   └── store.py         # In-memory result store
├── llm/
│   ├── __init__.py      # Provider factory
│   ├── base.py          # Abstract interface
│   ├── groq_provider.py
│   ├── openai_provider.py
│   └── anthropic_provider.py
├── models/
│   └── response.py      # Pydantic schemas
└── static/
    └── index.html       # Web UI
```

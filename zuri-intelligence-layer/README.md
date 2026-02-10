Zuri Intelligence Layer
=======================

This service is the **LLM-powered intelligence layer** that sits between Safaricom Zuri's channels (WhatsApp, app, web, etc.) and the underlying telco systems.

### What it does

- **Understands user messages** and maps them to high-level intents (buy airtime, buy data, M-PESA flows, account help, etc.).
- **Fills and validates slots** (amount, phone, bundle size, period, transaction ID) using deterministic extractors plus optional LLM assistance.
- **Applies safety rules** so that low-confidence / ambiguous requests fall back to menus or human agents, never to unsafe actions.
- **Calls Zuri backend APIs** through a thin adapter layer, never exposing raw user text to core systems.

### High-level architecture

- `app/main.py` – FastAPI entrypoint, wiring config, logging, and routes.
- `app/api/` – Public HTTP contract (`/api/chat`, `/api/health`).
- `app/core/` – Intent catalog, NLU, dialogue policy (what to do next).
- `app/state/` – Conversation state and slot tracking.
- `app/slots/` – Deterministic slot extractors for Kenyan telco use-cases.
- `app/llm/` – LLM client + prompts + response validation.
- `app/adapters/` – Zuri client and intent→action mapping.
- `app/responses/` – Human-facing copy, confirmations, menus.
- `app/safety/` – Confidence thresholds, safe fallbacks.
- `data/prompts/` – Editable prompt text files.

### Running locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The OpenAPI docs will be available at `http://localhost:8000/docs`.

### Configuration

Configuration is managed via environment variables in `.env` (see `app/config/settings.py` for all options). Important ones:

- `ENVIRONMENT` – `local|dev|staging|prod`
- `LLM_API_KEY` – API key for your LLM provider
- `LLM_MODEL` – e.g. `gpt-4.1-mini`

### Tests

Run the tests with:

```bash
pytest
```


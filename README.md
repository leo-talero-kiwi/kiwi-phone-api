# kiwi-phone-api

FastAPI microservice that normalizes phone numbers to E.164 format for NANP numbers
(US / Puerto Rico, country code +1). Built as a Kiwi workflow demo:
`feature-spec → dev-plan → code-development → adg-code-review → pr-description`.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Liveness check → `{"status": "ok"}` |
| `POST` | `/normalize` | Normalize a single phone number to E.164 |
| `POST` | `/batch-normalize` | Normalize a list of phone numbers (per-item results) |

### POST /normalize

```json
// Request
{"phone": "7873204362"}

// Response 200
{"normalized": "+17873204362"}

// Response 422 (invalid input)
{"detail": "Phone number too short: '123'.", "code": "INVALID_PHONE"}
```

### POST /batch-normalize

```json
// Request
{"phones": ["7873204362", "123", null]}

// Response 200
[
  {"input": "7873204362", "normalized": "+17873204362", "success": true, "error": null},
  {"input": "123",        "normalized": null,            "success": false, "error": "..."},
  {"input": null,         "normalized": null,            "success": false, "error": "..."}
]
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn kiwi_phone_api.main:app --reload
```

Interactive API docs available at `http://localhost:8000/docs`.

## Tests

```bash
pytest
```

Runs 43 tests with 100% branch coverage enforced via `pytest-cov`.

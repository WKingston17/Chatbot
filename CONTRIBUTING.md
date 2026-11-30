# Contributing

Small personal project, so keep changes small too.

```bash
make setup      # venv + dependencies + npm ci
make test       # backend tests, no model needed
make build      # front end build
```

The tests replace llama.cpp with a fake object (`backend/tests/conftest.py`), so they run anywhere. CI runs them and the front end build.

Do not commit model files, `.env` or `frontend/.env.production`.

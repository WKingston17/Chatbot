# TurboPech (Chatbot)

[Français](README.fr.md)

A small chat application that runs a GGUF model locally with llama.cpp. The backend is a single FastAPI file with streaming; the front end is React with Mantine. No account, no cloud provider, no database.

## What this is, and how it relates to TurboChat

This is the first version of what became [TurboChat](https://github.com/WKingston17/TurboChat). TurboChat does everything this repository does (local model chat included) and much more: provider adapters, retrieval over documents, cited and verified answers. If you want a product, use TurboChat.

I kept this repository, with a narrower purpose: **the minimal version**. About 360 lines of backend, readable in one sitting, as a starting point for a local chat or to understand how to wire llama-cpp-python to a streaming web UI. It also holds deployment notes for running the backend on a rented GPU (Paperspace Gradient), which TurboChat does not have.

It started as a school-help chat. The system prompt is now neutral and set with the `SYSTEM_PROMPT` variable.

## Stack

Python 3.10+, FastAPI, sse-starlette, llama-cpp-python. React 18, Vite 7, Mantine.

## Run it

You need a GGUF model file, for example a quantized Llama 3.1 8B Instruct. `backend/download_models.sh` lists download URLs; check that they are still valid before using it.

```bash
make setup           # venv, API dependencies, npm ci
make setup-llama     # llama-cpp-python (compiles C++ if no prebuilt wheel fits)
cp backend/.env.example backend/.env    # then set MODEL_PATH
make backend         # http://127.0.0.1:8000
make frontend        # http://localhost:3000
```

Without a model the API starts anyway and answers 503 on `/chat`; the interface shows "Modèle non chargé". `start_app.sh` does the same steps in one script.

Useful variables (see `backend/.env.example`): `MODEL_PATH`, `MODEL_DIR`, `GPU_LAYERS`, `CORS_ORIGINS`, `SYSTEM_PROMPT`.

## Tests

```bash
make test
```

14 tests of the API (completion, streaming, stats, validation, CORS, model switching). They use a fake model, so they say nothing about llama.cpp itself or about answer quality. Nothing here was run against a real GGUF model during this audit, because no model file was available.

CI (`.github/workflows/ci.yml`) runs the tests, builds the front end and runs `npm audit`.

## Architecture

```mermaid
flowchart LR
    B[Browser<br/>React + Mantine] -->|/api/chat| A[FastAPI]
    A --> L[llama-cpp-python]
    L --> M[(GGUF file)]
    B --> LS[(localStorage<br/>conversations)]
```

Endpoints and details: `docs/ARCHITECTURE.md`.

## Deployment on a GPU host

`backend/GRADIENT_DEPLOYMENT.md` (French) describes a Paperspace Gradient setup. For a production front end, copy `frontend/.env.production.example` to `frontend/.env.production`, set the backend URL and run `frontend/build_for_production.sh`. Set `CORS_ORIGINS` on the backend to the address of the front end. The Dockerfile and Gradient scripts were updated but not run.

## Limits

- No authentication or rate limiting: keep it on loopback or behind a proxy. See `docs/SECURITY_AUDIT.md`.
- One model at a time, one generation at a time in practice.
- Conversations live in the browser only.
- The interface is in French.
- `MODIFICATIONS.md` is the original change log of the first version, in French, and is kept as is.

## Licence

No licence file was present in this repository; all rights are reserved until I add one.

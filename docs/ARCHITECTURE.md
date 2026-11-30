# Architecture

Two parts: a FastAPI backend that wraps llama.cpp, and a React front end. There is no database, no retrieval and no remote provider.

```mermaid
flowchart LR
    B[Browser<br/>React + Mantine] -->|"POST /api/chat (Vite proxy or VITE_API_URL)"| A[FastAPI app.py]
    A --> L[llama-cpp-python<br/>Llama instance]
    L --> M[(GGUF file in models/)]
    B -->|conversations| LS[(localStorage)]
```

## Backend (`backend/app.py`)

| Endpoint | Purpose |
|---|---|
| `GET /status` | Is a model loaded, load time, context size, inference statistics |
| `GET /system-stats` | CPU, memory, platform |
| `GET /models` | `.gguf` files found in `MODEL_DIR` |
| `POST /change-model` | Unload the current model and load another file of `MODEL_DIR` |
| `POST /chat` | One completion, or a server-sent event stream when `stream` is true |

Streaming sends JSON events: `chunk` for each piece of text, then `end` with the full text and timings, or `error`.

The model is loaded once at startup, from `MODEL_PATH`. If the file is missing or llama-cpp-python is not installed, the API still starts and answers 503 on `/chat`. That is also what lets the tests run without a model (they substitute a fake object for `Llama`).

## Front end

- `ModelContext`: model status, list, switch.
- `ConversationContext`: conversations kept in the browser's `localStorage`, export to Markdown.
- Pages: Chat, History, Settings (model and generation parameters), Resources.
- In development, Vite proxies `/api/*` to `localhost:8000` and strips the prefix. When `VITE_API_URL` is set (production build), an axios interceptor strips `/api` and calls that URL directly.

## Relationship with TurboChat

TurboChat is the successor: it has the same local-model chat and much more (document research, providers). This repository stays as the small version: one backend file you can read in ten minutes.

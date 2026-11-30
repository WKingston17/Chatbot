# Security audit

Scope: `backend/app.py`, the front end, dependencies, deployment scripts. Method: reading the code, running the tests, `npm audit`. Date: November 2026.

## Fixed in this branch

| Issue | Fix |
|---|---|
| CORS `*` with credentials on an API that can load model files | Origins from `CORS_ORIGINS` (default: `localhost:3000`), no credentials, only GET/POST |
| `/change-model` joined a client-supplied name to the model directory (`../../` escape, any file passed to llama.cpp) | Only a bare `*.gguf` file name is accepted |
| No limits on `/chat` parameters or message roles | Roles restricted to system/user/assistant, bounded `max_tokens`, `temperature`, message count and size |
| `uvicorn.run(..., host="0.0.0.0", reload=True)` and `start_app.sh` listening on all interfaces | Loopback by default (`HOST` to change it); no auto-reload |
| `frontend/.env.production` committed | Untracked and ignored; `.env.production.example` added. It only contained a placeholder URL, so nothing sensitive was exposed. It stays in the git history, which I did not rewrite. |
| Production build called `/api/...` on the backend, which has no `/api` prefix, so a production build with `VITE_API_URL` could not work | Prefix stripped when `VITE_API_URL` is set |
| 14 npm advisories (1 critical, 10 high), outdated Vite, Axios, React Router | Upgraded, 3 unused packages removed: `npm audit` reports 0 |
| Model-not-loaded returned as 500 | 503 |
| Docker image copied the whole backend folder including a possible `.env` and model files | `.dockerignore` added |
| `llama-cpp-python` pinned to a 2023 release; `sentence-transformers` installed but unused | Llama moved to `requirements-llama.txt` (current), unused dependency dropped |

## Open

1. **No authentication.** Anyone who can reach the port can use your GPU/CPU, switch the loaded model (among the files of `MODEL_DIR`) and read system statistics. Keep it on loopback or put an authenticating proxy in front.
2. **No rate limiting and no cap on concurrent generations.** One request can occupy the model for a long time.
3. **`/system-stats` and `/status` reveal host details** (platform, memory, model path). Harmless on loopback, not on the internet.
4. **Conversations are stored unencrypted in the browser's `localStorage`.**
5. **The Docker and Gradient files were not run** (no GPU, no Docker daemon on the machine used). I updated the CUDA flag (`GGML_CUDA`) and the requirements split but treat them as untested.

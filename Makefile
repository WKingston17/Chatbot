# Raccourcis. `make help` liste les cibles.
PYTHON ?= python3
VENV   ?= backend/.venv

.PHONY: help setup setup-llama backend frontend test build

help:
	@echo "make setup        venv + dépendances de l'API + npm ci"
	@echo "make setup-llama  installe llama-cpp-python (compile du C++ si besoin)"
	@echo "make backend      API sur http://127.0.0.1:8000"
	@echo "make frontend     interface sur http://localhost:3000"
	@echo "make test         tests du backend (sans modèle)"
	@echo "make build        compile le frontend"

setup:
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/pip install -U pip
	$(VENV)/bin/pip install -r backend/requirements-dev.txt
	cd frontend && npm ci

setup-llama:
	$(VENV)/bin/pip install -r backend/requirements-llama.txt

backend:
	cd backend && .venv/bin/uvicorn app:app --host 127.0.0.1 --port 8000

frontend:
	cd frontend && npm run dev

test:
	cd backend && .venv/bin/python -m pytest

build:
	cd frontend && npm run build

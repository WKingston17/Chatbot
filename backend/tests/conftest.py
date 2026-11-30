import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from fastapi.testclient import TestClient

import app as app_module


class FakeLlama:
    """Remplace llama.cpp : renvoie une réponse fixe, sans charger de modèle."""

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.calls = []

    def create_chat_completion(self, messages, stream=False, **params):
        self.calls.append({"messages": messages, "stream": stream, **params})
        if stream:
            return iter(
                {"choices": [{"delta": {"content": part}}]} for part in ("Bon", "jour", "")
            )
        return {"choices": [{"message": {"role": "assistant", "content": "Bonjour"}}]}


@pytest.fixture()
def fake_model(monkeypatch):
    fake = FakeLlama()
    monkeypatch.setattr(app_module, "model_instance", fake)
    return fake


@pytest.fixture()
def client():
    # sans `with`, le lifespan (chargement du modèle) n'est pas lancé
    return TestClient(app_module.app)

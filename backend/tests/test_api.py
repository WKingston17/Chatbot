import json

import app as app_module


def test_root(client):
    assert client.get("/").status_code == 200


def test_status_without_model(client, monkeypatch):
    monkeypatch.setattr(app_module, "model_instance", None)
    assert client.get("/status").json() == {"status": "Model not loaded"}


def test_chat_without_model_is_503(client, monkeypatch):
    monkeypatch.setattr(app_module, "model_instance", None)
    r = client.post("/chat", json={"messages": [{"role": "user", "content": "salut"}]})
    assert r.status_code == 503


def test_chat_returns_completion_and_stats(client, fake_model):
    r = client.post("/chat", json={"messages": [{"role": "user", "content": "salut"}]})
    assert r.status_code == 200
    body = r.json()
    assert body["choices"][0]["message"]["content"] == "Bonjour"
    assert "response_time" in body["stats"]


def test_system_prompt_is_prepended(client, fake_model):
    client.post("/chat", json={"messages": [{"role": "user", "content": "salut"}]})
    sent = fake_model.calls[0]["messages"]
    assert sent[0]["role"] == "system" and sent[1]["role"] == "user"


def test_client_system_message_is_kept(client, fake_model):
    client.post(
        "/chat",
        json={"messages": [{"role": "system", "content": "Réponds en vers."}, {"role": "user", "content": "x"}]},
    )
    sent = fake_model.calls[0]["messages"]
    assert [m["role"] for m in sent] == ["system", "user"]
    assert sent[0]["content"] == "Réponds en vers."


def test_streaming_emits_chunks_then_end(client, fake_model):
    with client.stream(
        "POST", "/chat", json={"messages": [{"role": "user", "content": "salut"}], "stream": True}
    ) as r:
        events = [json.loads(line[5:].strip()) for line in r.iter_lines() if line.startswith("data:")]
    assert [e["type"] for e in events] == ["chunk", "chunk", "end"]
    assert events[-1]["data"] == "Bonjour"


def test_invalid_role_and_parameters_are_rejected(client, fake_model):
    assert client.post("/chat", json={"messages": [{"role": "root", "content": "x"}]}).status_code == 422
    assert client.post("/chat", json={"messages": []}).status_code == 422
    bad = {"messages": [{"role": "user", "content": "x"}], "max_tokens": 10**9}
    assert client.post("/chat", json=bad).status_code == 422


def test_stats_accumulate(client, fake_model):
    before = app_module.model_info["inference_stats"]["total_requests"]
    client.post("/chat", json={"messages": [{"role": "user", "content": "x"}]})
    assert app_module.model_info["inference_stats"]["total_requests"] == before + 1


def test_cors_only_allows_configured_origins(client):
    ok = client.get("/", headers={"Origin": "http://localhost:3000"})
    assert ok.headers.get("access-control-allow-origin") == "http://localhost:3000"
    other = client.get("/", headers={"Origin": "https://evil.example"})
    assert "access-control-allow-origin" not in other.headers


def test_models_lists_only_gguf(client, tmp_path, monkeypatch):
    (tmp_path / "a.gguf").write_bytes(b"x" * 10)
    (tmp_path / "notes.txt").write_text("x")
    monkeypatch.setattr(app_module, "MODEL_DIR", str(tmp_path))
    names = [m["filename"] for m in client.get("/models").json()["models"]]
    assert names == ["a.gguf"]


def test_change_model_refuses_paths(client, monkeypatch):
    monkeypatch.setattr(app_module, "Llama", lambda **kw: None)
    for bad in ["../../etc/passwd", "sub/dir.gguf", "model.bin", "/abs/path.gguf"]:
        r = client.post("/change-model", params={"model_file": bad})
        assert r.status_code == 400, bad


def test_change_model_loads_file(client, tmp_path, monkeypatch):
    (tmp_path / "petit.gguf").write_bytes(b"x")
    monkeypatch.setattr(app_module, "MODEL_DIR", str(tmp_path))
    monkeypatch.setattr(app_module, "MODEL_PATH", "avant.gguf")
    loaded = {}

    def fake_llama(**kw):
        loaded.update(kw)
        return object()

    monkeypatch.setattr(app_module, "Llama", fake_llama)
    r = client.post("/change-model", params={"model_file": "petit.gguf"})
    assert r.status_code == 200
    assert loaded["model_path"].endswith("petit.gguf")


def test_change_model_unknown_file_is_404(client, tmp_path, monkeypatch):
    monkeypatch.setattr(app_module, "MODEL_DIR", str(tmp_path))
    monkeypatch.setattr(app_module, "Llama", lambda **kw: None)
    assert client.post("/change-model", params={"model_file": "absent.gguf"}).status_code == 404

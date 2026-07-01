from pathlib import Path

from fastapi.testclient import TestClient

from backend.main import app


def test_health() -> None:
    client = TestClient(app)
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_pipeline_run_text(tmp_path: Path, monkeypatch) -> None:
    import backend.main as bm

    monkeypatch.setattr(bm, "_OUT", tmp_path)
    client = TestClient(app)
    r = client.post(
        "/api/pipeline/run",
        json={
            "content": "REQ-1: hello world\n",
            "mode": "text",
            "suite_name": "api_smoke",
        },
    )
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["suite_name"] == "api_smoke"
    assert "cases" in data["artifact"]

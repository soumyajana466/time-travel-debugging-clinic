from fastapi.testclient import TestClient
from langgraph.checkpoint.memory import MemorySaver
from app.graph.workflow import build_graph
from app.main import app


def test_dashboard_and_time_travel_api_flow(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    prev_graph = getattr(app.state, "graph", None)
    app.state.graph = build_graph(MemorySaver())
    client = TestClient(app)
    try:
        home = client.get("/")
        assert home.status_code == 200
        assert "Time-Travel Debugging Clinic" in home.text

        batch = client.post("/screen/batch")
        assert batch.status_code == 200
        assert batch.json()["count"] == 12

        screen = client.post("/screen/loan-007")
        assert screen.status_code == 200
        assert screen.json()["result"]["decision"] == "approved"

        history = client.get("/threads/loan-007/history")
        assert history.status_code == 200
        checkpoints = history.json()["checkpoints"]
        assert len(checkpoints) >= 4
        assert "details" in checkpoints[0]

        intake_cp = next(cp for cp in checkpoints if cp["node"] == "intake")
        replay = client.post(
            "/threads/loan-007/replay",
            json={
                "checkpoint_id": intake_cp["checkpoint_id"],
                "state_edit": {
                    "applicant": {
                        "application_id": "loan-007",
                        "name": "Gita",
                        "credit_score": 680,
                        "annual_income": 600000,
                        "requested_amount": 1500000,
                        "risk_flags": ["identity_mismatch", "document_tampering"],
                    }
                },
            },
        )
        assert replay.status_code == 200
        assert replay.json()["result"]["decision"] == "rejected"
    finally:
        app.state.graph = prev_graph

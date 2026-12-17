from types import SimpleNamespace
from app.graph.nodes import build_risk_prompt, risk_check

def test_risk_prompt_uses_actual_applicant_state_key():
    state = {"applicant":{"application_id":"loan-prompt-test",
                          "risk_flags":["identity_mismatch"]}}
    prompt = build_risk_prompt(state)
    assert "loan-prompt-test" in prompt
    assert "identity_mismatch" in prompt

def test_risk_check_does_not_drop_applicant_context(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    state = {"applicant":{"application_id":"loan-prompt-test",
                          "risk_flags":["identity_mismatch"]},"checks":[]}
    result = risk_check(state)
    assert result["prompt_context_present"] is True
    assert result["risk_check"]["risk_points"] == 35
    assert result["llm_assessment"] is None

def test_risk_check_calls_gemini_when_api_key_set(monkeypatch):
    captured = {}

    class FakeModels:
        def generate_content(self, *, model, contents, config):
            captured["model"] = model
            captured["contents"] = contents
            captured["config"] = config
            return SimpleNamespace(text="High fraud risk due to identity_mismatch.")

    class FakeClient:
        def __init__(self, *, api_key):
            captured["api_key"] = api_key
            self.models = FakeModels()

    import google.genai as genai

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    monkeypatch.setattr(genai, "Client", FakeClient)

    state = {"applicant":{"application_id":"loan-prompt-test",
                          "risk_flags":["identity_mismatch"]},"checks":[]}
    result = risk_check(state)
    assert captured["api_key"] == "test-key"
    assert captured["model"] == "gemini-3.5-flash-lite"
    assert "loan-prompt-test" in captured["contents"]
    assert result["llm_model"] == "gemini-3.5-flash-lite"
    assert result["llm_assessment"] == "High fraud risk due to identity_mismatch."
    assert result["risk_check"]["risk_points"] == 35

from app.graph.nodes import decision_router

def test_exact_30_risk_score_is_approved():
    state = {"checks":[{"risk_points":15},{"risk_points":15},{"risk_points":0}]}
    result = decision_router(state)
    assert result["risk_score"] == 30
    assert result["route"] == "approve"

def test_exact_70_risk_score_is_rejected():
    state = {"checks":[{"risk_points":35},{"risk_points":35},{"risk_points":0}]}
    assert decision_router(state)["route"] == "reject"

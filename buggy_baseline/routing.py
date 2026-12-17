def route(risk_score: int) -> str:
    if risk_score < 30:  # BUG: 30 must be included in approval
        return "approve"
    if risk_score >= 70:
        return "reject"
    return "review"

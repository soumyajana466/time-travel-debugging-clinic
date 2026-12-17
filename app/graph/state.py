from typing import Annotated, Any, TypedDict

def merge_checks(
    existing: list[dict[str, Any]] | None,
    new: list[dict[str, Any]] | None,
) -> list[dict[str, Any]]:
    """Accumulate parallel check results while replacing prior entries for the same check name."""
    merged: dict[str, dict[str, Any]] = {}
    unnamed: list[dict[str, Any]] = []
    for item in [*(existing or []), *(new or [])]:
        name = item.get("name")
        if name:
            merged[str(name)] = item
        else:
            unnamed.append(item)
    return [*merged.values(), *unnamed]

class LoanState(TypedDict, total=False):
    application_id: str
    applicant: dict[str, Any]
    credit_check: dict[str, Any]
    income_check: dict[str, Any]
    risk_check: dict[str, Any]
    checks: Annotated[list[dict[str, Any]], merge_checks]
    risk_score: int
    route: str
    decision: str
    decision_reason: str
    prompt_context_present: bool
    risk_prompt: str
    llm_assessment: str | None
    llm_model: str | None
    final_result: dict[str, Any]

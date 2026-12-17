import json
import os
from typing import Any
from .state import LoanState

RISK_PROMPT_TEMPLATE = "Assess fraud and identity risk. Applicant profile: {applicant_profile}"
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
RISK_SYSTEM_INSTRUCTION = (
    "Provide a concise 1-2 sentence fraud and identity risk assessment "
    "based only on the applicant profile."
)

def intake(state: LoanState) -> dict[str, Any]:
    applicant = state["applicant"]
    return {"application_id": applicant["application_id"], "checks": []}

def credit_check(state: LoanState) -> dict[str, Any]:
    applicant = state["applicant"]
    score = int(applicant.get("credit_score", 0))
    result = {
        "name": "credit",
        "passed": score >= 650,
        "credit_score": score,
        "risk_points": 0 if score >= 700 else 15 if score >= 650 else 35,
    }
    return {"credit_check": result, "checks": [result]}

def income_check(state: LoanState) -> dict[str, Any]:
    applicant = state["applicant"]
    income = int(applicant.get("annual_income", 0))
    requested = int(applicant.get("requested_amount", 1))
    ratio = requested / max(income, 1)
    result = {
        "name": "income",
        "passed": ratio <= 3.0,
        "loan_to_income_ratio": round(ratio, 2),
        "risk_points": 0 if ratio <= 2.0 else 15 if ratio <= 3.0 else 35,
    }
    return {"income_check": result, "checks": [result]}

def build_risk_prompt(state: LoanState) -> str:
    # Fixed: canonical state key is "applicant", not "applicant_profile".
    applicant_profile = json.dumps(state.get("applicant", {}), sort_keys=True)
    return RISK_PROMPT_TEMPLATE.format(applicant_profile=applicant_profile)

def assess_risk_with_llm(prompt: str) -> tuple[str | None, str | None]:
    """Call Gemini with the rendered risk prompt when an API key is configured."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip() or os.getenv("GOOGLE_API_KEY", "").strip()
    if not api_key:
        return None, None
    model = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=RISK_SYSTEM_INSTRUCTION,
                temperature=0.2,
                max_output_tokens=200,
            ),
        )
        text = (getattr(response, "text", None) or "").strip()
        return text or None, model
    except Exception as exc:
        return f"LLM call failed: {exc}", model

def risk_check(state: LoanState) -> dict[str, Any]:
    prompt = build_risk_prompt(state)
    applicant = state["applicant"]
    flags = applicant.get("risk_flags", [])
    points = min(100, len(flags) * 35)
    llm_assessment, llm_model = assess_risk_with_llm(prompt)
    result = {
        "name": "risk",
        "passed": not flags,
        "risk_flags": list(flags),
        "risk_points": points,
        "llm_model": llm_model,
        "llm_assessment": llm_assessment,
    }
    return {
        "risk_check": result,
        "checks": [result],
        "prompt_context_present": '"application_id"' in prompt,
        "risk_prompt": prompt,
        "llm_model": llm_model,
        "llm_assessment": llm_assessment,
    }

def decision_router(state: LoanState) -> dict[str, Any]:
    score = min(100, sum(int(c.get("risk_points", 0)) for c in state.get("checks", [])))
    # Inclusive boundaries are intentional: 30 approves, 70 rejects.
    if score <= 30:
        route = "approve"
    elif score >= 70:
        route = "reject"
    else:
        route = "review"
    return {"risk_score": score, "route": route}

def approve(state: LoanState) -> dict[str, Any]:
    return {"decision": "approved", "decision_reason": "Risk score is within the approval band."}

def manual_review(state: LoanState) -> dict[str, Any]:
    return {"decision": "manual_review", "decision_reason": "Risk score requires human review."}

def reject(state: LoanState) -> dict[str, Any]:
    return {"decision": "rejected", "decision_reason": "Risk score is in the rejection band."}

def finalize(state: LoanState) -> dict[str, Any]:
    return {"final_result": {
        "application_id": state.get("application_id"),
        "decision": state.get("decision", "pending"),
        "risk_score": state.get("risk_score"),
        "route": state.get("route"),
        "reason": state.get("decision_reason"),
        "llm_model": state.get("llm_model"),
        "llm_assessment": state.get("llm_assessment"),
        "checks": state.get("checks", []),
    }}

import json

def build_prompt(state: dict) -> str:
    # BUG: actual state key is "applicant".
    applicant_profile = json.dumps(state.get("applicant_profile", {}))
    return f"Assess applicant risk: {applicant_profile}"

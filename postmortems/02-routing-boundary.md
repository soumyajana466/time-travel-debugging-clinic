# Postmortem 2 — Borderline application routed incorrectly

**Symptom:** An application with risk score exactly at the approval boundary went to manual review rather than approval.

**First bad checkpoint:** The `decision_router` checkpoint, where state first contains `risk_score: 30` and `route: "review"`. The preceding checkpoint contains check results but no route, so the router is the first divergence.

**Root cause:** Approval used strict `< 30`, while policy defines an inclusive approval band (`<= 30`). Equality fell through to review.

**Fix:** Use `risk_score <= 30`; retain inclusive rejection at `risk_score >= 70`; values between the boundaries go to review.

**Test added:** `tests/test_routing.py` covers exactly 30 and exactly 70. The 30-point assertion fails with the strict comparison and passes with the inclusive comparison.

**Earlier detection:** Specify interval inclusivity before coding; test each boundary and adjacent values; log score and route together; review routing conditions against the policy table.

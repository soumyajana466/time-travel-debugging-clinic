# Postmortem 3 — Risk prompt received an empty profile

**Symptom:** The risk node completed without an exception, but the prompt contained an empty applicant profile and omitted risk flags.

**First bad checkpoint:** The `risk_check` checkpoint. It shows `prompt_context_present: false` and an empty profile in `risk_prompt`, even though the preceding state contains `applicant`. Intake is correct; prompt construction is the first point where the data disappears.

**Root cause:** The graph state schema uses `applicant`, but the prompt builder read `applicant_profile`. A `.get(..., {})` fallback hid the mismatch.

**Fix:** Read the canonical `applicant` key and serialize that object into the prompt. Preserve an explicit context-presence indicator.

**Test added:** `tests/test_prompt_state.py` checks that the rendered prompt includes the application ID and risk flags and that context is present.

**Earlier detection:** Keep prompt variables and graph state keys in one typed contract; validate required prompt variables; test rendered prompts rather than only final outputs; fail fast or emit a structured warning for missing context.

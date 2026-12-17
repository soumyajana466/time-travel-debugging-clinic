# Postmortem 1 — Parallel results overwritten

**Symptom:** Final state intermittently contained fewer than three check results even though credit, income, and risk branches ran.

**First bad checkpoint:** The first checkpoint after parallel branch writes where `metadata.writes` identifies a check node but the `checks` list contains only that branch's result. Compare consecutive snapshots: a later branch replaces rather than accumulates the earlier item. In a real incident, identify this by comparing `checks` and `metadata.writes`, not by guessing from the final decision.

**Root cause:** The shared `checks` channel used a last-write-wins reducer. Each parallel node returned a one-item list under the same key, and the reducer replaced the existing list.

**Fix:** Declare `checks: Annotated[list[dict], operator.add]`. Each branch emits one item; the reducer appends the parallel updates.

**Test added:** `tests/test_parallel_state.py` asserts the final state includes exactly credit, income, and risk. It fails with last-write-wins and passes with `operator.add`.

**Earlier detection:** Define reducers for every state key written by parallel nodes; add fan-out/fan-in tests that assert all branch outputs; inspect checkpoint state immediately after parallel work; review shared state channels as concurrency contracts.

from typing import Any

def compact_state(state: dict[str, Any] | None) -> dict[str, Any]:
    state = state or {}
    checks = state.get("checks", [])
    return {
        "application_id": state.get("application_id"),
        "decision": state.get("decision"),
        "route": state.get("route"),
        "risk_score": state.get("risk_score"),
        "checks_count": len(checks) if isinstance(checks, list) else None,
        "prompt_context_present": state.get("prompt_context_present"),
        "llm_model": state.get("llm_model"),
        "has_llm_assessment": bool(state.get("llm_assessment")),
    }

def infer_node(snapshot, snapshots_by_id: dict[str, Any] | None = None) -> str:
    metadata = getattr(snapshot, "metadata", {}) or {}
    writes = metadata.get("writes") or {}
    if writes:
        return ", ".join(str(k) for k in writes.keys())
    if snapshots_by_id:
        parent_cfg = getattr(snapshot, "parent_config", None) or {}
        parent_id = parent_cfg.get("configurable", {}).get("checkpoint_id")
        parent = snapshots_by_id.get(parent_id) if parent_id else None
        parent_next = list(getattr(parent, "next", ()) or ()) if parent else []
        if parent_next:
            return ", ".join(str(n) for n in parent_next)
    return str(metadata.get("source") or "unknown")

def snapshot_to_history_item(snapshot, snapshots_by_id: dict[str, Any] | None = None) -> dict[str, Any]:
    values = getattr(snapshot, "values", {}) or {}
    config = getattr(snapshot, "config", {}) or {}
    metadata = getattr(snapshot, "metadata", {}) or {}
    parent = getattr(snapshot, "parent_config", None) or {}
    return {
        "checkpoint_id": config.get("configurable", {}).get("checkpoint_id"),
        "parent_checkpoint_id": parent.get("configurable", {}).get("checkpoint_id"),
        "created_at": getattr(snapshot, "created_at", None),
        "node": infer_node(snapshot, snapshots_by_id=snapshots_by_id),
        "step": metadata.get("step"),
        "source": metadata.get("source"),
        "next": list(getattr(snapshot, "next", ()) or ()),
        "state_summary": compact_state(values),
        "details": {
            "applicant": values.get("applicant"),
            "checks": values.get("checks", []),
            "risk_prompt": values.get("risk_prompt"),
            "llm_assessment": values.get("llm_assessment"),
            "decision_reason": values.get("decision_reason"),
        },
    }

def snapshots_to_history_items(snapshots: list[Any]) -> list[dict[str, Any]]:
    by_id = {
        (getattr(s, "config", {}) or {}).get("configurable", {}).get("checkpoint_id"): s
        for s in snapshots
    }
    return [snapshot_to_history_item(s, snapshots_by_id=by_id) for s in snapshots]

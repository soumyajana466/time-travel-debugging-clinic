from langgraph.graph import END, START, StateGraph
from .nodes import approve, credit_check, decision_router, finalize, income_check, intake, manual_review, reject, risk_check
from .state import LoanState

def build_graph(checkpointer):
    builder = StateGraph(LoanState)
    for name, node in [
        ("intake", intake), ("credit_check", credit_check), ("income_check", income_check),
        ("risk_check", risk_check), ("decision_router", decision_router),
        ("approve", approve), ("manual_review", manual_review), ("reject", reject),
        ("finalize", finalize),
    ]:
        builder.add_node(name, node)
    builder.add_edge(START, "intake")
    builder.add_edge("intake", "credit_check")
    builder.add_edge("intake", "income_check")
    builder.add_edge("intake", "risk_check")
    builder.add_edge(["credit_check", "income_check", "risk_check"], "decision_router")
    builder.add_conditional_edges("decision_router", lambda s: s["route"], {
        "approve": "approve", "review": "manual_review", "reject": "reject"
    })
    builder.add_edge("approve", "finalize")
    builder.add_edge("manual_review", "finalize")
    builder.add_edge("reject", "finalize")
    builder.add_edge("finalize", END)
    return builder.compile(checkpointer=checkpointer)

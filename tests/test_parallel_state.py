from app.dataset import APPLICATIONS

def test_parallel_check_results_are_all_preserved(graph):
    result = graph.invoke({"applicant":dict(APPLICATIONS[0]),"checks":[]},
                          config={"configurable":{"thread_id":"parallel-test"}})
    assert {c["name"] for c in result["checks"]} == {"credit","income","risk"}
    assert len(result["checks"]) == 3

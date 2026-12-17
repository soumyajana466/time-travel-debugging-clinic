from app.dataset import APPLICATIONS, EXPECTED_DECISIONS

def test_all_twelve_applications_have_expected_decisions(graph):
    actual = {}
    for applicant in APPLICATIONS:
        result = graph.invoke({"applicant":dict(applicant),"checks":[]},
                              config={"configurable":{"thread_id":applicant["application_id"]}})
        actual[applicant["application_id"]] = result["decision"]
    assert actual == EXPECTED_DECISIONS

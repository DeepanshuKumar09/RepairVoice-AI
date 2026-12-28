
from app.agents.graph import run_repairvoice


def run_test(name, visit_id, user_input, customer_message=""):

    print(f"\n===== {name} =====")

    result = run_repairvoice(
        visit_id=visit_id,
        user_input=user_input,
        customer_message=customer_message,
    )

    print("Call status:", result.get("call_status"))
    print("Detail status:", result.get("detail_status"))
    print("Decision status:", result.get("decision_status"))
    print("Final status:", result.get("final_status"))

    return result


def test_no_answer():

    result = run_test(
        "NO ANSWER TEST",
        3,
        "no answer",
    )

    assert result["call_status"] == "no_answer"
    assert "detail_status" not in result


def test_invalid_response():

    result = run_test(
        "INVALID RESPONSE TEST",
        4,
        "7",
    )

    assert result["call_status"] == "invalid"
    assert "detail_status" not in result


def test_urgent_issue():

    result = run_test(
        "URGENT ISSUE TEST",
        5,
        "1",
        "My AC is producing a burning smell.",
    )

    assert result["detail_status"] == "handoff"
    assert result.get("handoff_reason")


if __name__ == "__main__":

    test_no_answer()
    test_invalid_response()
    test_urgent_issue()

    print("\nAll graph routing tests passed!")

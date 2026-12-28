from app.database.mongo import human_handoffs


def test_handoff_logging():
    handoff = human_handoffs.find_one(
        {"agent": "DetailAgent"},
        sort=[("created_at", -1)]
    )

    assert handoff is not None
    assert handoff["status"] == "pending"

    print("\n===== SAVED HUMAN HANDOFF =====")
    print("Customer ID:", handoff["customer_id"])
    print("Reason:", handoff["handoff_reason"])
    print("Agent:", handoff["agent"])
    print("Status:", handoff["status"])

    print("\nHandoff logging test passed!")


if __name__ == "__main__":
    test_handoff_logging()
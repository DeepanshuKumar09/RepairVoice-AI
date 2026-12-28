
from app.agents.detail_agent import DetailAgent


def test_rag_during_conversation():

    agent = DetailAgent()
    customer_id = 101

    print("\n===== REPAIR DETAIL COLLECTION =====")

    first = agent.process_message(
        customer_id,
        "My refrigerator is not cooling."
    )

    print("Status:", first["status"])
    print("Details:", first["details"])

    assert first["details"]["appliance"] is not None

    print("\n===== CUSTOMER FAQ QUESTION =====")

    second = agent.process_message(
        customer_id,
        "How much will the repair cost?"
    )

    print("Status:", second["status"])
    print("Message:", second["message"])
    print("Handoff reason:", second.get("handoff_reason"))

    assert second["status"] == "handoff"
    assert second["details"]["appliance"] == first["details"]["appliance"]

    print("\n===== CONVERSATION HISTORY =====")

    conversation = agent.get_conversation(customer_id)

    for message in conversation["history"]:
        print(message)


if __name__ == "__main__":
    test_rag_during_conversation()

    print("\nDetail Agent RAG integration test passed!")

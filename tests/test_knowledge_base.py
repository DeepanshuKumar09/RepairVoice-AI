from pprint import pprint

from app.rag.knowledge_base import knowledge_base


def test_faq_retrieval():

    print("\n===== REFRIGERATOR QUESTION =====")

    result = knowledge_base.answer_question(
        "My fridge is not cooling. What could be the issue?"
    )

    pprint(result)

    assert result["status"] == "answered"


def test_unknown_price_question():

    print("\n===== REPAIR PRICE QUESTION =====")

    result = knowledge_base.answer_question(
        "How much will the repair cost?"
    )

    pprint(result)

    assert result["status"] == "handoff"


def test_unknown_question():

    print("\n===== UNKNOWN QUESTION =====")

    result = knowledge_base.answer_question(
        "Do you provide free home insurance?"
    )

    pprint(result)

    assert result["status"] == "handoff"


if __name__ == "__main__":

    test_faq_retrieval()
    test_unknown_price_question()
    test_unknown_question()

    print("\nAll knowledge base tests passed!")
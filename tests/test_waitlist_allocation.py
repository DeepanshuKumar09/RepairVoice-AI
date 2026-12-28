
from app.agents.decision_agent import DecisionAgent
from app.database.models import Visit


def test_waitlist_allocation():

    agent = DecisionAgent()

    try:
        print("\n===== WAITLIST ALLOCATION TEST =====")

        cancelled_visit = agent.db.query(Visit).filter(
            Visit.id == 1
        ).first()

        if not cancelled_visit:
            print("Cancelled appointment not found.")
            return

        result = agent.fill_cancelled_slot(cancelled_visit)

        print("\nAllocation result:")
        print(result)

        print("\n===== UPDATED WAITING LIST =====")

        from app.database.models import WaitingListEntry

        entries = agent.db.query(WaitingListEntry).order_by(
            WaitingListEntry.id
        ).all()

        for entry in entries:
            print(
                entry.id,
                entry.customer_id,
                entry.appliance,
                entry.status
            )

        assert result["status"] in [
            "waitlist_assigned",
            "slot_unfilled",
            "handoff"
        ]

    finally:
        agent.close()


if __name__ == "__main__":
    test_waitlist_allocation()

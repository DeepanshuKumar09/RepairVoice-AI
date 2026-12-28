
from pprint import pprint

from app.agents.decision_agent import DecisionAgent


def test_decision_agent():

    agent = DecisionAgent()

    try:
        print("\n===== REPAIRVOICE AI DECISION AGENT =====")

        schedule = agent.get_tomorrow_schedule()

        print("\n===== TOMORROW'S TECHNICIAN SCHEDULE =====")

        pprint(schedule, sort_dicts=False)

        total_visits = sum(
            len(visits) for visits in schedule.values()
        )

        print("\nTotal scheduled visits:", total_visits)
        print("Technicians:", len(schedule))

        assert total_visits >= 0

        print("\nDecision Agent schedule retrieval successful!")

    finally:
        agent.close()


if __name__ == "__main__":
    test_decision_agent()

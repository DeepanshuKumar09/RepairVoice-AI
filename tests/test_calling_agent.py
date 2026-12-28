
from app.agents.calling_agent import CallingAgent


def test_calling_agent():
    agent = CallingAgent()

    try:
        print("\n===== REPAIRVOICE AI CALL SIMULATION =====")

        visit_id = 1

        visit, customer = agent.get_customer_visit(visit_id)

        if not visit:
            print("Visit not found.")
            return

        print(f"\nCalling: {customer.name}")
        print(f"Appointment ID: {visit.id}")
        print(f"Appliance: {visit.appliance}")

        print("\nOptions:")
        print("1. Confirm appointment")
        print("2. Cancel appointment")
        print("3. Reschedule appointment")

        user_input = input("\nEnter customer response: ")

        result = agent.process_response(visit_id, user_input)

        print("\nAgent Result:")
        print(result)

    finally:
        agent.close()


if __name__ == "__main__":
    test_calling_agent()

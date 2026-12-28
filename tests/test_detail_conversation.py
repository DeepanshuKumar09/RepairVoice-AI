from app.agents.detail_agent import DetailAgent

agent = DetailAgent()
customer_id = 101

messages = [
    "My refrigerator is not cooling.",
    "I live at 25 MP Nagar, near DB Mall, Bhopal.",
    "Tomorrow afternoon would be good."
]

for message in messages:
    print("\nCustomer:", message)

    result = agent.process_message(customer_id, message)

    print("\nAgent:", result["message"])
    print("Status:", result["status"])

    if result["status"] == "completed":
        print("\nFinal structured details:")
        print(result["details"])
        break
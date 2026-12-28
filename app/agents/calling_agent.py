
from datetime import datetime

from app.database.postgres import SessionLocal
from app.database.models import Customer, Visit, CallResponse
from app.database.mongo import call_transcripts


class CallingAgent:

    def __init__(self):
        self.db = SessionLocal()

    def get_customer_visit(self, visit_id):
        """Fetch the visit and its customer."""
        visit = self.db.get(Visit, visit_id)

        if not visit:
            return None, None

        customer = self.db.get(Customer, visit.customer_id)
        return visit, customer

    def log_response(
        self,
        customer_id,
        visit_id,
        response_type,
        response_value,
        call_status,
    ):
        """Save structured call response in PostgreSQL."""
        response = CallResponse(
            customer_id=customer_id,
            visit_id=visit_id,
            response_type=response_type,
            response_value=response_value,
            call_status=call_status,
        )

        self.db.add(response)
        self.db.commit()

    def log_transcript(self, visit_id, customer_id, message, decision):
        """Save conversation log in MongoDB."""
        call_transcripts.insert_one({
            "visit_id": visit_id,
            "customer_id": customer_id,
            "message": message,
            "decision": decision,
            "timestamp": datetime.now(),
        })

    def process_response(self, visit_id, user_input):
        """Process the customer's response to an appointment call."""

        visit, customer = self.get_customer_visit(visit_id)

        if not visit:
            return {"status": "error", "message": "Visit not found."}

        if not customer:
            return {"status": "error", "message": "Customer not found."}

        response = str(user_input).strip().lower()

        if response in ("no answer", "not answered", "timeout"):
            decision = "no_answer"

            self.log_response(
                customer.id, visit.id,
                "no_answer", response, "no_answer"
            )

            self.log_transcript(
                visit.id, customer.id, response, decision
            )

            return {
                "status": decision,
                "message": "Customer did not answer the call."
            }

        if response in ("1", "confirm", "yes"):
            visit.status = "confirmed"
            decision = "confirmed"

        elif response in ("2", "cancel", "no"):
            visit.status = "cancelled"
            decision = "cancelled"

        elif response in ("3", "reschedule"):
            decision = "reschedule_requested"

        elif response in (
            "do not call me again",
            "don't call me again",
            "stop calling",
        ):
            decision = "do_not_call"

        else:
            decision = "invalid"

        self.log_response(
            customer.id,
            visit.id,
            decision,
            response,
            "answered",
        )

        self.log_transcript(
            visit.id, customer.id, response, decision
        )

        return {
            "status": decision,
            "message": self.get_message(decision),
            "visit_id": visit.id,
            "customer_id": customer.id,
        }

    @staticmethod
    def get_message(decision):
        messages = {
            "confirmed": "Your appointment has been confirmed.",
            "cancelled": "Your appointment has been cancelled.",
            "reschedule_requested": "Let's collect your preferred rescheduling details.",
            "do_not_call": "Your request has been recorded for human follow-up.",
            "invalid": "Invalid response. Please press 1, 2, or 3.",
        }

        return messages.get(decision, "Unknown response.")

    def close(self):
        self.db.close()


from datetime import datetime, timezone

from app.database.mongo import human_handoffs
from app.intelligence.llm import extract_repair_details
from app.rag.knowledge_base import knowledge_base


class DetailAgent:

    REQUIRED_FIELDS = [
        "appliance",
        "problem_description",
        "address",
        "preferred_time",
    ]

    FAQ_KEYWORDS = {
        "price", "cost", "charge", "charges", "fee",
        "fees", "estimate", "payment", "expensive",
        "repair", "service", "warranty", "insurance",
    }

    QUESTION_STARTERS = {
        "what", "how", "why", "when", "where",
        "can", "could", "do", "does", "is", "are",
        "will", "would", "tell",
    }

    def __init__(self):
        self.conversations = {}

    # --------------------------------------------------
    # HUMAN HANDOFF LOGGING
    # --------------------------------------------------

    def log_handoff(
        self,
        customer_id,
        visit_id,
        message,
        reason,
        details=None,
    ):

        document = {
            "customer_id": customer_id,
            "visit_id": visit_id,
            "customer_message": message,
            "handoff_reason": reason,
            "agent": "DetailAgent",
            "status": "pending",
            "details": details or {},
            "created_at": datetime.now(timezone.utc),
        }

        try:
            result = human_handoffs.insert_one(document)

            print(
                f"[Detail Agent] Handoff saved: "
                f"{result.inserted_id}"
            )

            return str(result.inserted_id)

        except Exception as error:

            print(
                f"[Detail Agent] Handoff logging failed: {error}"
            )

            return None

    # --------------------------------------------------
    # FAQ DETECTION
    # --------------------------------------------------

    def is_faq_question(self, message):

        text = message.lower().strip()

        words = set(
            text.replace("?", "").replace(",", "").split()
        )

        if "?" in message:
            return True

        if words.intersection(self.FAQ_KEYWORDS):
            return True

        first_word = text.split()[0] if text.split() else ""

        return first_word in self.QUESTION_STARTERS

    # --------------------------------------------------
    # MAIN MESSAGE PROCESSING
    # --------------------------------------------------

    def process_message(
        self,
        customer_id,
        message,
        visit_id=None,
    ):

        if customer_id not in self.conversations:

            self.conversations[customer_id] = {
                "history": [],
                "details": {},
            }

        conversation = self.conversations[customer_id]

        print("\n[Detail Agent] Processing customer message...")

        previous_details = conversation["details"]

        conversation["history"].append(
            f"Customer: {message}"
        )

        # --------------------------------------------------
        # FAQ / RAG HANDLING
        # --------------------------------------------------

        if self.is_faq_question(message):

            print("[Detail Agent] Checking knowledge base...")

            faq_result = knowledge_base.answer_question(message)

            faq_status = faq_result["status"]
            response = faq_result["answer"]

            if faq_status == "handoff":

                status = "handoff"

                handoff_reason = faq_result.get(
                    "reason",
                    "Customer question requires human support."
                )

                self.log_handoff(
                    customer_id=customer_id,
                    visit_id=visit_id,
                    message=message,
                    reason=handoff_reason,
                    details=previous_details,
                )

            else:

                handoff_reason = None

                missing_fields = [
                    field
                    for field in self.REQUIRED_FIELDS
                    if not previous_details.get(field)
                ]

                if missing_fields:

                    status = "needs_followup"

                    next_field = missing_fields[0].replace(
                        "_", " "
                    )

                    response += (
                        f"\n\nAlso, could you please provide "
                        f"your {next_field}?"
                    )

                else:

                    status = "completed"

            conversation["history"].append(
                f"Agent: {response}"
            )

            print(f"[Detail Agent] FAQ status: {faq_status}")
            print(f"[Detail Agent] Status: {status}")

            return {
                "status": status,
                "details": previous_details,
                "message": response,
                "urgent": previous_details.get("urgent", False),
                "handoff_reason": handoff_reason,
                "faq_status": faq_status,
            }

        # --------------------------------------------------
        # REPAIR DETAIL EXTRACTION
        # --------------------------------------------------

        previous_history = "\n".join(
            conversation["history"][:-1]
        )

        print("[Detail Agent] Extracting structured information...")

        result = extract_repair_details(
            customer_message=message,
            conversation=(
                f"Previous conversation:\n{previous_history}\n"
                f"Previously collected details:\n{previous_details}"
            ),
        )

        new_details = result.model_dump()

        # Preserve previously collected values.
        merged_details = dict(previous_details)

        for field, value in new_details.items():

            if value is not None and value != []:
                merged_details[field] = value

        # Recalculate missing required fields.
        missing_fields = [
            field
            for field in self.REQUIRED_FIELDS
            if not merged_details.get(field)
        ]

        merged_details["missing_fields"] = missing_fields
        merged_details["needs_followup"] = bool(missing_fields)

        conversation["details"] = merged_details

        # --------------------------------------------------
        # SAFETY AND FOLLOW-UP HANDLING
        # --------------------------------------------------

        if merged_details.get("urgent"):

            status = "handoff"

            handoff_reason = (
                merged_details.get("handoff_reason")
                or "Urgent appliance safety issue."
            )

            response = (
                "This issue may be dangerous. "
                "I am forwarding it to our human support team."
            )

            self.log_handoff(
                customer_id=customer_id,
                visit_id=visit_id,
                message=message,
                reason=handoff_reason,
                details=merged_details,
            )

        elif missing_fields:

            status = "needs_followup"

            handoff_reason = None

            if merged_details.get("followup_question"):

                response = merged_details["followup_question"]

            else:

                response = (
                    f"Could you please provide your "
                    f"{missing_fields[0].replace('_', ' ')}?"
                )

        else:

            status = "completed"

            handoff_reason = None

            response = (
                "Thank you! Your repair details have been collected."
            )

            merged_details["followup_question"] = None

        conversation["history"].append(
            f"Agent: {response}"
        )

        print(f"[Detail Agent] Status: {status}")

        return {
            "status": status,
            "details": merged_details,
            "message": response,
            "urgent": merged_details.get("urgent", False),
            "handoff_reason": handoff_reason,
        }

    # --------------------------------------------------
    # CONVERSATION RETRIEVAL
    # --------------------------------------------------

    def get_conversation(self, customer_id):

        return self.conversations.get(customer_id, {})

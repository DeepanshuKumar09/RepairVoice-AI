from sqlalchemy.exc import IntegrityError
from datetime import date, timedelta, datetime
from datetime import timezone
from app.database.mongo import decision_logs, human_handoffs

from app.database.postgres import SessionLocal
from app.database.models import (
    Visit,
    Technician,
    WaitingListEntry,
    Customer,
)
from app.database.mongo import decision_logs


class DecisionAgent:

    REQUIRED_FIELDS = [
        "appliance",
        "problem_description",
        "address",
        "preferred_time",
    ]

    def __init__(self):
        self.db = SessionLocal()

    def log_decision(self, visit_id, decision, reason):
        """Store agent decisions in MongoDB."""

        try:
            decision_logs.insert_one({
                "visit_id": visit_id,
                "decision": decision,
                "reason": reason,
                "timestamp": datetime.utcnow(),
            })
        except Exception as error:
            print(f"MongoDB decision logging failed: {error}")

    def find_available_technician(self, visit):
        """Find a technician with matching skills and free time."""

        technicians = self.db.query(Technician).filter(
            Technician.is_available == True
        ).all()

        appliance = (visit.appliance or "").strip().lower()

        for technician in technicians:

            skills = {
                skill.strip().lower()
                for skill in str(technician.skills).split(",")
            }

            if appliance not in skills:
                continue

            conflict = self.db.query(Visit).filter(
                Visit.technician_id == technician.id,
                Visit.scheduled_date == visit.scheduled_date,
                Visit.time_slot == visit.time_slot,
                Visit.status.in_(["scheduled", "confirmed"]),
                Visit.id != visit.id,
            ).first()

            if not conflict:
                return technician

        return None

    def assign_technician(self, visit):
        """Assign an available technician to an appointment."""

        technician = self.find_available_technician(visit)

        if not technician:
            reason = (
                "No technician with matching skills is available "
                "for the requested appointment slot."
            )

            self.log_decision(visit.id, "human_handoff", reason)

            return {
                "status": "handoff",
                "reason": reason,
            }

        visit.technician_id = technician.id

        try:
            self.db.commit()

        except IntegrityError:
            self.db.rollback()

            reason = (
                "Technician slot became unavailable during assignment. "
                "Human review is required."
            )

            self.log_decision(visit.id, "human_handoff", reason)

            return {
                "status": "handoff",
                "reason": reason,
            }

        reason = (
            f"Assigned {technician.name} based on skill "
            "compatibility and slot availability."
        )

        self.log_decision(
            visit.id,
            "technician_assigned",
            reason,
        )

        return {
            "status": "assigned",
            "technician_id": technician.id,
            "technician_name": technician.name,
            "reason": reason,
        }

    def fill_cancelled_slot(self, cancelled_visit):
        """Offer a cancelled appointment slot to a compatible waiting customer."""

        if cancelled_visit.status != "cancelled":
            return {
                "status": "error",
                "reason": "The appointment is not cancelled.",
            }

        technician = self.db.query(Technician).filter(
            Technician.id == cancelled_visit.technician_id
        ).first()

        if not technician or not technician.is_available:
            return {
                "status": "slot_unfilled",
                "reason": "The original technician is unavailable.",
            }

        technician_skills = {
            skill.strip().lower()
            for skill in str(technician.skills).split(",")
        }

        waiting_entries = self.db.query(WaitingListEntry).filter(
            WaitingListEntry.status == "waiting"
        ).all()

        # High-priority entries are considered first.
        priority_order = {
            "high": 0,
            "normal": 1,
            "low": 2,
        }

        waiting_entries.sort(
            key=lambda entry: priority_order.get(
                str(entry.priority).lower(), 3
            )
        )

        for entry in waiting_entries:

            # Preferred time must match the cancelled slot.
            if entry.preferred_time != cancelled_visit.time_slot:
                continue

            # Check preferred date when provided.
            if (
                entry.preferred_date
                and entry.preferred_date != cancelled_visit.scheduled_date
            ):
                continue

            appliance = (entry.appliance or "").strip().lower()

            if appliance not in technician_skills:
                continue

            customer = self.db.query(Customer).filter(
                Customer.id == entry.customer_id
            ).first()

            if not customer:
                continue

            new_visit = Visit(
                customer_id=entry.customer_id,
                technician_id=technician.id,
                scheduled_date=cancelled_visit.scheduled_date,
                time_slot=cancelled_visit.time_slot,
                appliance=entry.appliance,
                problem_description=entry.problem_description,
                address=customer.address,
                status="scheduled",
            )

            self.db.add(new_visit)
            entry.status = "scheduled"

            try:
                self.db.commit()

            except IntegrityError as error:
                self.db.rollback()

                print("\n===== DATABASE INTEGRITY ERROR =====")
                print("Actual error:", error.orig)


                reason = (
                    f"Database integrity error during waitlist allocation: "
                    f"{error.orig}"
                )

                self.log_decision(
                    cancelled_visit.id,
                    "human_handoff",
                    reason,
                )

                return {
                    "status": "handoff",
                    "reason": reason,
                }

            reason = (
                f"Waiting-list customer {customer.name} assigned "
                f"to the cancelled {cancelled_visit.time_slot} "
                f"slot with {technician.name}. "
                "Appliance, skills and preferred time matched."
            )

            self.log_decision(
                new_visit.id,
                "waitlist_assigned",
                reason,
            )

            return {
                "status": "waitlist_assigned",
                "customer": customer.name,
                "technician": technician.name,
                "visit_id": new_visit.id,
                "time_slot": cancelled_visit.time_slot,
                "appliance": entry.appliance,
                "reason": reason,
            }

        reason = (
            "No waiting-list customer matched the cancelled "
            "appointment's time slot and technician skills."
        )

        self.log_decision(
            cancelled_visit.id,
            "slot_unfilled",
            reason,
        )

        return {
            "status": "slot_unfilled",
            "reason": reason,
        }

    def process_decision(self, visit_id, details=None):
        """Process scheduling decisions for a customer appointment."""

        visit = self.db.query(Visit).filter(
            Visit.id == visit_id
        ).first()

        if not visit:
            return {
                "status": "error",
                "reason": "Appointment not found.",
            }

        if visit.status == "cancelled":
            return self.fill_cancelled_slot(visit)

        if details and details.get("urgent"):
            reason = details.get(
                "handoff_reason",
                "Potentially dangerous appliance issue.",
            )

            self.log_handoff(
                visit_id=visit.id,
                customer_id=visit.customer_id,
                reason=reason,
                details=details
            )
            
            self.log_decision(
                visit.id,
                "human_handoff",
                reason,
            )

            return {
                "status": "handoff",
                "reason": reason,
            }

        if details:

            missing = [
                field for field in self.REQUIRED_FIELDS
                if not details.get(field)
            ]

            if missing:
                return {
                    "status": "needs_followup",
                    "missing_fields": missing,
                    "reason": "Required customer details are incomplete.",
                }

            visit.appliance = details["appliance"]
            visit.problem_description = details["problem_description"]
            visit.address = details["address"]

        if visit.technician_id:
            return {
                "status": "already_assigned",
                "technician_id": visit.technician_id,
                "reason": "Appointment already has a technician.",
            }

        return self.assign_technician(visit)

    def get_tomorrow_schedule(self):
        """Return tomorrow's appointments grouped by technician."""

        tomorrow = date.today() + timedelta(days=1)

        visits = self.db.query(Visit).filter(
            Visit.scheduled_date == tomorrow,
            Visit.status.in_(["scheduled", "confirmed"]),
        ).order_by(
            Visit.technician_id,
            Visit.time_slot,
        ).all()

        schedule = {}

        for visit in visits:

            technician = None

            if visit.technician_id:
                technician = self.db.query(Technician).filter(
                    Technician.id == visit.technician_id
                ).first()

            customer = self.db.query(Customer).filter(
                Customer.id == visit.customer_id
            ).first()

            technician_name = (
                technician.name if technician else "Unassigned"
            )

            if technician_name not in schedule:
                schedule[technician_name] = []

            schedule[technician_name].append({
                "visit_id": visit.id,
                "customer_id": visit.customer_id,
                "time_slot": visit.time_slot,
                "appliance": visit.appliance,
                "problem": visit.problem_description,
                "address": visit.address or (
                    customer.address if customer else None
                ),
                "status": visit.status,
            })

        return schedule

    def log_handoff(self, visit_id, customer_id, reason, details=None):
        try:
            result = human_handoffs.insert_one({
                "visit_id": visit_id,
                "customer_id": customer_id,
                "handoff_reason": reason,
                "agent": "DecisionAgent",
                "status": "pending",
                "details": details or {},
                "created_at": datetime.now(timezone.utc)
            })

            print(f"[Decision Agent] Handoff saved: {result.inserted_id}")
            return str(result.inserted_id)

        except Exception as error:
            print(f"[Decision Agent] Handoff logging failed: {error}")
            return None
    
    def close(self):
        self.db.close()


import json
from datetime import date, timedelta
from pathlib import Path

from sqlalchemy import select
from app.database.postgres import SessionLocal
from app.database.models import (
    Customer,
    Technician,
    Visit,
    WaitingListEntry,
)

DATA_DIR = Path(__file__).resolve().parent / "data"


def load_json(filename):
    with open(DATA_DIR / filename, "r", encoding="utf-8") as file:
        return json.load(file)


def seed_database():
    db = SessionLocal()

    try:
        customers_data = load_json("customers.json")
        technicians_data = load_json("technicians.json")
        visits_data = load_json("visits.json")
        waiting_data = load_json("waiting_list.json")

        # Insert customers without duplicates
        for item in customers_data:
            customer = db.get(Customer, item["id"])

            if not customer:
                db.add(Customer(**item))

        # Insert technicians without duplicates
        for item in technicians_data:
            technician = db.get(Technician, item["id"])

            if not technician:
                db.add(Technician(**item))

        db.flush()

        # Tomorrow's appointment date
        tomorrow = date.today() + timedelta(days=1)

        # Insert visits without duplicates
        for item in visits_data:
            visit = db.get(Visit, item["id"])

            if not visit:
                db.add(
                    Visit(
                        id=item["id"],
                        customer_id=item["customer_id"],
                        technician_id=item["technician_id"],
                        scheduled_date=tomorrow,
                        time_slot=item["time_slot"],
                        appliance=item["appliance"],
                        problem_description=item["problem_description"],
                        status=item["status"],
                    )
                )

        # Insert waiting list entries
        for item in waiting_data:
            entry = db.get(WaitingListEntry, item["id"])

            if not entry:
                db.add(
                    WaitingListEntry(
                        id=item["id"],
                        customer_id=item["customer_id"],
                        appliance=item["appliance"],
                        problem_description=item["problem_description"],
                        preferred_date=tomorrow,
                        preferred_time=item["preferred_time"],
                        priority=item["priority"],
                        status=item["status"],
                    )
                )

        db.commit()

        print("Database seeded successfully!")
        print(f"Customers: {db.query(Customer).count()}")
        print(f"Technicians: {db.query(Technician).count()}")
        print(f"Visits: {db.query(Visit).count()}")
        print(f"Waiting list: {db.query(WaitingListEntry).count()}")

    except Exception as error:
        db.rollback()
        print("Database seeding failed:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()

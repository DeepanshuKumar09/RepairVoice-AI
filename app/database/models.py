
from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    ForeignKey,
    Text,
    Boolean,
    Index,
    text,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


# 1. Customers
class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), unique=True, nullable=False)
    language = Column(String(20), default="English")
    address = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    visits = relationship("Visit", back_populates="customer")


# 2. Technicians
class Technician(Base):
    __tablename__ = "technicians"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20))
    skills = Column(Text)
    is_available = Column(Boolean, default=True)

    visits = relationship("Visit", back_populates="technician")


# 3. Visits / Appointments
class Visit(Base):
    __tablename__ = "visits"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        Integer, ForeignKey("customers.id"), nullable=False
    )

    technician_id = Column(
        Integer, ForeignKey("technicians.id"), nullable=True
    )

    scheduled_date = Column(Date, nullable=False)
    time_slot = Column(String(50), nullable=False)

    appliance = Column(String(100))
    problem_description = Column(Text)
    address = Column(Text)
    landmark = Column(String(255))

    status = Column(String(30), default="scheduled")
    # scheduled, confirmed, cancelled, reschedule_requested

    created_at = Column(DateTime, default=datetime.utcnow)

    customer = relationship("Customer", back_populates="visits")
    technician = relationship("Technician", back_populates="visits")

    __table_args__ = (
        Index(
            "uq_active_technician_slot",
            "technician_id",
            "scheduled_date",
            "time_slot",
            unique=True,
            postgresql_where=text(
                "status IN ('scheduled', 'confirmed') "
                "AND technician_id IS NOT NULL"
            ),
        ),
    )


# 4. Waiting list
class WaitingListEntry(Base):
    __tablename__ = "waiting_list"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        Integer, ForeignKey("customers.id"), nullable=False
    )

    appliance = Column(String(100))
    problem_description = Column(Text)
    preferred_date = Column(Date)
    preferred_time = Column(String(50))
    priority = Column(String(20), default="normal")

    status = Column(String(30), default="waiting")
    # waiting, assigned, contacted, rejected

    created_at = Column(DateTime, default=datetime.utcnow)


# 5. Call responses
class CallResponse(Base):
    __tablename__ = "call_responses"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        Integer, ForeignKey("customers.id"), nullable=False
    )

    visit_id = Column(
        Integer, ForeignKey("visits.id"), nullable=True
    )

    response_type = Column(String(30), nullable=False)
    # confirm, cancel, reschedule, no_answer, invalid_key

    response_value = Column(Text)
    call_status = Column(String(30), default="completed")

    created_at = Column(DateTime, default=datetime.utcnow)

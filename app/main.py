
import streamlit as st
import pandas as pd

from app.database.postgres import SessionLocal
from app.database.models import Visit, Customer
from app.database.mongo import human_handoffs
from app.agents.graph import run_repairvoice
from app.agents.decision_agent import DecisionAgent


st.set_page_config(
    page_title="RepairVoice AI",
    page_icon="🔧",
    layout="wide"
)

st.title("🔧 RepairVoice AI")
st.caption("AI-powered appliance repair calling and technician scheduling")

# -------------------------
# DATABASE DATA
# -------------------------

db = SessionLocal()

try:
    visits = (
        db.query(Visit)
        .filter(Visit.status.in_(["scheduled", "confirmed"]))
        .order_by(Visit.id)
        .all()
    )

    visit_options = {}

    for visit in visits:
        customer = db.get(Customer, visit.customer_id)

        if customer:
            visit_options[
                f"Visit {visit.id} | {customer.name} | {visit.time_slot}"
            ] = visit.id

finally:
    db.close()


# -------------------------
# DASHBOARD METRICS
# -------------------------

col1, col2, col3 = st.columns(3)

col1.metric("Active Appointments", len(visits))
col2.metric("Technicians", 3)
col3.metric("Waiting List", 4)

st.divider()


# -------------------------
# CUSTOMER CALL SIMULATION
# -------------------------

st.header("📞 Customer Calling Simulation")

if not visit_options:
    st.warning("No active appointments available.")
else:
    with st.form("call_form"):

        selected_visit = st.selectbox(
            "Select customer appointment",
            list(visit_options.keys())
        )

        call_response = st.radio(
            "Customer response",
            ["1 - Confirm", "2 - Cancel", "3 - Reschedule",
             "No Answer", "7 - Invalid Response",
             "Do not call me again"]
        )

        customer_message = st.text_area(
            "Customer message (English / Hindi / Hinglish)",
            placeholder="Example: My refrigerator is not cooling..."
        )

        submitted = st.form_submit_button(
            "Start AI Call Simulation",
            type="primary"
        )

    if submitted:

        visit_id = visit_options[selected_visit]

        response_mapping = {
            "1 - Confirm": "1",
            "2 - Cancel": "2",
            "3 - Reschedule": "3",
            "No Answer": "no answer",
            "7 - Invalid Response": "7",
            "Do not call me again": "do not call me again"
        }

        user_input = response_mapping[call_response]

        if user_input in ("1", "3") and not customer_message.strip():
            st.warning("Please enter the customer's repair details.")
        else:
            try:
                with st.spinner("AI agents are processing the call..."):

                    result = run_repairvoice(
                        visit_id=visit_id,
                        user_input=user_input,
                        customer_message=customer_message
                    )

                st.subheader("Call Processing Result")

                st.write("**Calling Agent:**", result.get("call_status"))
                st.write("**Detail Agent:**", result.get("detail_status"))
                st.write("**Decision Agent:**", result.get("decision_status"))

                if result.get("call_message"):
                    st.info(result["call_message"])

                if result.get("detail_message"):
                    st.write("**Customer Interaction:**")
                    st.info(result["detail_message"])

                if result.get("details"):
                    st.write("**Extracted Repair Details:**")
                    st.json(result["details"])

                if result.get("decision_result"):
                    st.write("**Scheduling Decision:**")
                    st.json(result["decision_result"])

                if result.get("handoff_reason"):
                    st.warning(
                        "Human Handoff: " + result["handoff_reason"]
                    )

            except Exception as error:
                st.error(f"Call processing failed: {error}")


st.divider()


# -------------------------
# TECHNICIAN SCHEDULE
# -------------------------

st.header("📅 Technician Schedule")

if st.button("Refresh Schedule"):
    st.rerun()

agent = DecisionAgent()

try:
    schedule = agent.get_tomorrow_schedule()

    if schedule:
        for technician, technician_visits in schedule.items():

            with st.expander(
                f"{technician} — {len(technician_visits)} visits",
                expanded=True
            ):
                st.dataframe(
                    pd.DataFrame(technician_visits),
                    use_container_width=True,
                    hide_index=True
                )
    else:
        st.info("No appointments scheduled for tomorrow.")

finally:
    agent.close()


st.divider()


# -------------------------
# HUMAN HANDOFFS
# -------------------------

st.header("🧑‍💼 Human Support Handoffs")

try:
    handoffs = list(
        human_handoffs.find(
            {"status": "pending"}
        ).sort("created_at", -1).limit(20)
    )

    if handoffs:
        for handoff in handoffs:
            with st.expander(
                f"{handoff.get('agent', 'Unknown Agent')} | "
                f"{handoff.get('handoff_reason', 'No reason provided')}"
            ):
                st.write("Customer ID:", handoff.get("customer_id"))
                st.write("Visit ID:", handoff.get("visit_id"))
                st.write("Status:", handoff.get("status"))
                st.json(handoff.get("details", {}))
    else:
        st.success("No pending human handoffs.")

except Exception as error:
    st.error(f"Could not retrieve handoffs: {error}")


st.caption("RepairVoice AI | LangGraph + LangChain + Gemini + PostgreSQL + MongoDB")

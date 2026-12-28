
from typing import TypedDict, Optional, Any

from langgraph.graph import StateGraph, START, END

from app.agents.calling_agent import CallingAgent
from app.agents.detail_agent import DetailAgent
from app.agents.decision_agent import DecisionAgent


# Shared state passed between LangGraph nodes.
class RepairVoiceState(TypedDict, total=False):

    visit_id: int
    customer_id: int

    user_input: str
    customer_message: str

    call_status: str
    call_message: str

    detail_status: str
    details: dict
    detail_message: str

    decision_status: str
    decision_result: dict

    handoff_reason: Optional[str]
    final_status: str


# Keep one DetailAgent instance so its conversation
# history survives between follow-up graph invocations.
detail_agent = DetailAgent()


# --------------------------------------------------
# NODE 1: CALLING AGENT
# --------------------------------------------------

def calling_node(state: RepairVoiceState):

    agent = CallingAgent()

    try:
        result = agent.process_response(
            visit_id=state["visit_id"],
            user_input=state["user_input"],
        )

        return {
            "call_status": result["status"],
            "call_message": result["message"],
            "customer_id": result.get("customer_id"),
        }

    finally:
        agent.close()


# --------------------------------------------------
# NODE 2: DETAIL AGENT
# --------------------------------------------------

def detail_node(state: RepairVoiceState):

    result = detail_agent.process_message(
        customer_id=state["customer_id"],
        message=state["customer_message"],
        visit_id=state["visit_id"],
    )

    return {
        "detail_status": result["status"],
        "details": result["details"],
        "detail_message": result["message"],
        "handoff_reason": result.get("handoff_reason"),
    }


# --------------------------------------------------
# NODE 3: DECISION AGENT
# --------------------------------------------------

def decision_node(state: RepairVoiceState):

    agent = DecisionAgent()

    try:
        result = agent.process_decision(
            visit_id=state["visit_id"],
            details=state.get("details"),
        )

        return {
            "decision_status": result["status"],
            "decision_result": result,
            "handoff_reason": (
                result.get("reason")
                if result["status"] == "handoff"
                else None
            ),
        }
    
    finally:
        agent.close()


# --------------------------------------------------
# ROUTING AFTER CALLING AGENT
# --------------------------------------------------

def route_after_calling(state: RepairVoiceState):

    status = state["call_status"]

    if status in ("confirmed", "reschedule_requested"):
        return "detail"

    if status == "cancelled":
        return "decision"

    return END


# --------------------------------------------------
# ROUTING AFTER DETAIL AGENT
# --------------------------------------------------

def route_after_detail(state: RepairVoiceState):

    status = state["detail_status"]

    if status == "completed":
        return "decision"

    if status == "handoff":
        return END

    if status == "needs_followup":
        return END

    return END


# --------------------------------------------------
# ROUTING AFTER DECISION AGENT
# --------------------------------------------------

def route_after_decision(state: RepairVoiceState):

    status = state["decision_status"]

    if status == "handoff":
        return END

    return END


# --------------------------------------------------
# BUILD LANGGRAPH
# --------------------------------------------------

def build_repairvoice_graph():

    workflow = StateGraph(RepairVoiceState)

    workflow.add_node("calling", calling_node)
    workflow.add_node("detail", detail_node)
    workflow.add_node("decision", decision_node)

    workflow.add_edge(START, "calling")

    workflow.add_conditional_edges(
        "calling",
        route_after_calling,
        {
            "detail": "detail",
            "decision": "decision",
            END: END,
        },
    )

    workflow.add_conditional_edges(
        "detail",
        route_after_detail,
        {
            "decision": "decision",
            END: END,
        },
    )

    workflow.add_conditional_edges(
        "decision",
        route_after_decision,
        {
            END: END,
        },
    )

    return workflow.compile()


# Compiled graph instance.
repairvoice_graph = build_repairvoice_graph()


# --------------------------------------------------
# PUBLIC EXECUTION FUNCTION
# --------------------------------------------------

def run_repairvoice(
    visit_id: int,
    user_input: str,
    customer_message: str = "",
):

    initial_state: RepairVoiceState = {
        "visit_id": visit_id,
        "user_input": user_input,
        "customer_message": customer_message,
    }

    return repairvoice_graph.invoke(initial_state)

# RepairVoice AI — Integration Design

## 1. Overview

RepairVoice AI uses a multi-agent architecture to automate customer appointment confirmation, repair information collection, technician scheduling and human escalation.

The proposed production integration connects the AI system with telephony services, backend APIs, PostgreSQL and MongoDB.

## 2. High-Level Architecture

```text
Customer
   |
Telephony Provider
   |
Webhook / Call Event API
   |
Backend Application
   |
LangGraph Orchestration
   |
   +-- Calling Agent
   |
   +-- Detail Agent
   |      |
   |      +-- Gemini LLM
   |      +-- RAG Knowledge Base
   |
   +-- Decision Agent
          |
          +-- Technician Scheduling
          +-- Waiting List Allocation
          +-- Human Handoff
   |
   +-----------------------+
   |                       |
PostgreSQL              MongoDB
   |                       |
Appointments          Transcripts
Customers             Agent Logs
Technicians           Handoffs
```

## 3. API Design

| API | Method | Purpose |
|---|---|---|
| `/api/calls/initiate` | POST | Initiate an outbound call |
| `/api/calls/webhook` | POST | Receive call status and customer response |
| `/api/customers/{id}` | GET | Retrieve customer information |
| `/api/visits/{id}` | GET | Retrieve appointment details |
| `/api/visits/{id}/confirm` | POST | Confirm appointment |
| `/api/visits/{id}/cancel` | POST | Cancel appointment |
| `/api/visits/{id}/reschedule` | POST | Request rescheduling |
| `/api/schedule/tomorrow` | GET | Retrieve technician schedule |
| `/api/handoffs` | GET | Retrieve pending human handoffs |

These endpoints describe the proposed production API; they are not all implemented in the current Streamlit prototype.

## 4. Webhook Workflow

When a customer receives an outbound call:

1. The telephony provider initiates the call.
2. The provider sends a webhook containing the call status.
3. The backend validates the event and identifies the customer.
4. The Calling Agent processes the response.
5. LangGraph routes the request to the appropriate agent.
6. The resulting appointment or handoff information is saved.
7. The backend acknowledges the webhook.

Example webhook payload:

```json
{
  "call_id": "CALL_1001",
  "customer_id": 101,
  "visit_id": 11,
  "call_status": "answered",
  "customer_response": "1"
}
```

## 5. Database Integration

### PostgreSQL

Stores structured operational information:

- Customers
- Technicians
- Visits
- Waiting-list entries
- Call responses

### MongoDB

Stores flexible records:

- Call transcripts
- Extracted repair details
- Agent decisions
- Human handoff records

## 6. Failure Handling

| Failure | Handling Strategy |
|---|---|
| Customer does not answer | Record no-answer status |
| Invalid keypad response | Log response and request valid input |
| LLM API unavailable | Retry with controlled limits; escalate if unresolved |
| Missing repair details | Ask customer a follow-up question |
| Urgent safety issue | Immediate human handoff |
| FAQ information unavailable | Human handoff instead of inventing an answer |
| Database connection failure | Log error and avoid acknowledging an unsaved operation |
| Technician unavailable | Check alternatives and escalate if no suitable technician exists |
| Duplicate webhook | Use call/event ID for idempotency |

## 7. Scheduling Safety

Technician allocation should use database transactions and a unique constraint on technician, appointment date and time slot for active visits.

This prevents two active appointments from occupying the same technician slot.

## 8. Security and Reliability

- Store credentials in environment variables.
- Use HTTPS for production API communication.
- Validate incoming webhook signatures.
- Restrict access to customer information.
- Maintain audit logs for agent decisions.
- Use retries with limits and idempotency for webhook processing.

## 9. Production Deployment

A production deployment could use:

- FastAPI as the backend API.
- A telephony provider such as Twilio.
- PostgreSQL for operational records.
- MongoDB for conversation logs.
- LangGraph for orchestration.
- Google Gemini for LLM processing.
- LangSmith for tracing and debugging.
- A cloud platform for application hosting.

## 10. Current Prototype vs Production

The current project implements simulated customer calling, agent orchestration, database integration, FAQ retrieval, technician scheduling and a Streamlit dashboard.

Live telephony, production webhooks and the proposed REST endpoints remain part of the integration design.


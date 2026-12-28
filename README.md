# RepairVoice AI

**AI-Powered Customer Calling, Repair Detail Extraction & Technician Scheduling System**

RepairVoice AI is an intelligent multi-agent system designed to automate customer appointment confirmations, collect appliance repair information, manage technician schedules, and escalate urgent or unresolved cases to human support.

## Key Features

- **Calling Agent:** Simulates outbound customer calls with confirmation, cancellation, rescheduling, invalid response and no-answer handling.
- **Detail Agent:** Uses Gemini to extract structured repair information from English, Hindi and Hinglish conversations.
- **Decision Agent:** Manages technician assignment, appointment scheduling and waiting-list allocation.
- **RAG Knowledge Base:** Retrieves answers from a self-maintained appliance repair FAQ and escalates unavailable information.
- **Human Handoff:** Stores urgent and unresolved cases in MongoDB.
- **Database Integration:** PostgreSQL for structured operational data and MongoDB for conversation and decision logs.
- **Streamlit Dashboard:** Provides an interactive interface for call simulation, scheduling and handoff monitoring.

## Architecture

```text
                 Customer
                    |
                    v
              Calling Agent
                    |
              LangGraph Router
                    |
          +---------+---------+
          |                   |
          v                   v
      Detail Agent       Decision Agent
          |                   |
      Gemini LLM          Scheduling
          |                   |
      RAG Knowledge      Technician
        Base             Allocation
          |                   |
          +---------+---------+
                    |
              Human Handoff
                    |
          PostgreSQL + MongoDB
                    |
             Streamlit UI
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Agent Orchestration | LangGraph |
| LLM Framework | LangChain |
| Language Model | Google Gemini |
| Retrieval | Custom FAQ-based RAG |
| Relational Database | PostgreSQL |
| Document Database | MongoDB |
| Backend Logic | Python |
| Dashboard | Streamlit |
| Tracing | LangSmith |

## Project Structure

```text
repairvoice-ai/
├── app/
│   ├── agents/
│   │   ├── calling_agent.py
│   │   ├── detail_agent.py
│   │   ├── decision_agent.py
│   │   └── graph.py
│   ├── database/
│   │   ├── postgres.py
│   │   ├── mongo.py
│   │   └── models.py
│   ├── intelligence/
│   │   ├── llm.py
│   │   ├── prompts.py
│   │   └── schemas.py
│   ├── rag/
│   │   └── knowledge_base.py
│   ├── utils/
│   │   ├── config.py
│   │   └── logger.py
│   └── main.py
├── data/
│   ├── customers.json
│   ├── technicians.json
│   ├── visits.json
│   ├── waiting_list.json
│   ├── training_examples.jsonl
│   └── knowledge_base/
│       └── repair_faq.txt
├── tests/
├── output/
├── logs/
├── .env.example
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/DeepanshuKumar09/RepairVoice-AI.git
cd repairvoice-ai
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows:

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file using `.env.example`.

Configure the following variables:

```env
POSTGRES_HOST=localhost
POSTGRES_PORT=5433
POSTGRES_DB=repairvoice_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password

MONGO_URI=mongodb://localhost:27017/
MONGO_DB=repairvoice_ai

GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-3.6-flash

LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=repairvoice-ai
```

Never commit `.env` or expose API keys.

## Database Design

### PostgreSQL

PostgreSQL stores structured operational data:

- `customers` — customer information.
- `technicians` — technician profiles and skills.
- `visits` — appointment and repair information.
- `waiting_list` — customers waiting for appointments.
- `call_responses` — customer calling responses.

A partial unique index prevents active appointments from assigning the same technician to the same time slot.

### MongoDB

MongoDB stores flexible conversational and agent data:

- `call_transcripts`
- `extracted_details`
- `decision_logs`
- `human_handoffs`

This separation allows structured scheduling operations and flexible conversational logging.

## Running the Application

Start the Streamlit dashboard:

```bash
streamlit run app/main.py
```

The dashboard supports:

1. Customer appointment selection.
2. Simulated outbound call responses.
3. AI-based repair detail extraction.
4. Technician schedule viewing.
5. Human handoff monitoring.

## Testing

Run individual tests:

```bash
python -m tests.test_calling_agent
python -m tests.test_detail_rag
python -m tests.test_decision_agent
python -m tests.test_graph
python -m tests.test_waitlist_allocation
python -m tests.test_handoff_logging
```

The test scenarios cover invalid responses, unanswered calls, repair information extraction, urgent issues, unavailable pricing and technician allocation.

## Integration Design

The proposed production integration can connect:

- A telephony provider for outbound calls.
- Webhooks for receiving call status and customer responses.
- Backend APIs for appointment management.
- PostgreSQL for customer and scheduling records.
- MongoDB for conversation history and human handoffs.

The current implementation uses a simulated calling interface rather than a live telephony provider.

## Limitations and Future Improvements

- Integrate a production telephony provider.
- Add speech-to-text and text-to-speech calling.
- Implement persistent multi-turn conversation state.
- Improve semantic FAQ retrieval using vector embeddings.
- Add technician availability synchronization.
- Implement a dedicated human support dashboard.
- Expand automated integration and failure-recovery testing.

## Conclusion

RepairVoice AI demonstrates how multiple AI agents can coordinate customer communication, structured information extraction, knowledge retrieval, appointment scheduling and human escalation in a practical appliance repair service workflow.


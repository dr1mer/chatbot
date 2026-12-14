# Parking Reservation Chatbot

A four-stage parking assistant: RAG chatbot → admin approval → MCP file recorder → LangGraph orchestration.

## Setup

### 1. Start Weaviate locally

```bash
docker compose up -d
```

### 2. Install Dependecies
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure environment
Add your Gemini API key to .env file

### 4. Run the code

#### 1. RAG Chatbot
```bash
cd stage_1
python ingest.py       # load knowledge into Weaviate
python evaluate.py     # check Recall@3 and latency
```
![alt text](pictures/ingestion.png)

![alt text](pictures/ingestion_evaluation.png)


#### 2. Admin Service
```bash
cd stage_2
uvicorn admin_service:app --reload
```
![alt text](pictures/uvicorn_admin_service.png)


#### 3. MCP Server
```bash
cd stage_3
uvicorn mcp_server:api --reload
```
![alt text](pictures/mcp_server.png)


#### 4. Full Pipeline
```bash
cd stage_4
python run_chat.py
```

**Outside working hours**
![alt text](pictures/outside_working_hours.png)

**Approved request**
![alt text](pictures/admin_approve.png)

**Declined request**
![alt text](pictures/admin_decline.png)


**Confirmed Reservations**
![alt text](pictures/confirmed_reservations.png)

#### 5. Run the tests
```bash
pytest stage_1/tests stage_2/tests stage_3/tests stage_4/tests -v
```
![alt text](pictures/test_confirmation.png)



## Architecture
User → LangGraph (Stage 4)
         ├── chat node (Stage 1 RAG)
         ├── admin node (interrupt → Stage 2 approval)
         └── record node (Stage 3 MCP recorder)

## Security notes
- The MCP recorder requires MCP_SHARED_TOKEN — change it in .env.
- Stage 1 guardrails redact emails, phone numbers and cards from bot responses.
- Weaviate runs with anonymous access only for local development — do not expose port 8080 to the internet.


## Data Protection
- Static knowledge lives in Weaviate.
- Dynamic reservation data is only written to confirmed_reservations.txt after admin approval.
- The guardrail layer strips PII before it reaches the user.



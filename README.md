# Parking Reservation Chatbot

A four-stage parking assistant: RAG chatbot → admin approval → MCP file recorder → LangGraph orchestration.

## Github repo: https://github.com/dr1mer/chatbot/tree/main

## Setup

### 1. Start Weaviate locally

```bash
docker compose up -d
```

### 2. Install dependencies
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure environment
Fill in your Gemini API key and a long random `MCP_SHARED_TOKEN` in .env file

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
uvicorn mcp_server:api --port 8001 --reload
```
![alt text](pictures/mcp_server.png)


#### 4. Full Pipeline
The chatbot talks to the admin service in stage 2 and the MCP recorder in stage 3 over the network,
so start both first, each in its own terminal (steps 2 and 3 above), then:
```bash
cd stage_4
python run_chat.py
```
How the pieces connect:
- The graph posts each reservation to the admin service (`/request`). A person types YES or NO in the chat window, and the graph sends that reply to `/decision`. Only an approved reply continues.
- After approval the graph calls the `record_reservation_tool` of the MCP server. The server only accepts requests with the header `Authorization: Bearer <MCP_SHARED_TOKEN>`, and the tool checks the token again.
- Each line in `stage_3/confirmed_reservations.txt` has the format `Name | Car Number | Reservation Period | Approval Time` (UTC).
- If a service is down, the user gets a clear message and nothing is recorded.

**Outside working hours**

![alt text](pictures/outside_working_hours.png)

**Approved request**

![alt text](pictures/admin_approve.png)

![alt text](pictures/admin_approve_mcp.png)


**Declined request**

![alt text](pictures/admin_decline.png)

**Confirmed Reservations**

![alt text](pictures/confirmed_reservations.png)

#### 5. Run the tests
```bash
pytest stage_1/tests stage_2/tests stage_3/tests stage_4/tests -v
```
![alt text](pictures/test_confirmation.png?v=2)


## Security notes
- The MCP recorder requires MCP_SHARED_TOKEN — change it in .env.
- Stage 1 guardrails redact emails, phone numbers and cards from bot responses.
- Weaviate runs with anonymous access only for local development — do not expose port 8080 to the internet.


## Data Protection
- Static knowledge lives in Weaviate.
- Dynamic reservation data is only written to confirmed_reservations.txt after admin approval.
- The guardrail layer strips PII before it reaches the user.



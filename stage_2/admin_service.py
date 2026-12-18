from fastapi import FastAPI
from pydantic import BaseModel
from admin_agent import build_admin_request, interpret_admin_reply

app = FastAPI()
_pending: dict[str, dict] = {}

class Reservation(BaseModel):
    request_id: str
    name: str
    car_number: str
    period: str

class Decision(BaseModel):
    request_id: str
    reply: str

@app.post("/request")
def create_request(res: Reservation):
    _pending[res.request_id] = res.model_dump()
    message = build_admin_request(res.model_dump())
    return {"message": message, "request_id": res.request_id}

@app.post("/decision")
def submit_decision(decision: Decision):
    if decision.request_id not in _pending:
        return {"error": "request not found"}
    approved = interpret_admin_reply(decision.reply)
    _pending.pop(decision.request_id)   # a request can be decided only once
    return {"request_id": decision.request_id, "approved": approved}
import sys
import json
import re
import uuid
import asyncio
from pathlib import Path
from datetime import date

import httpx

_STAGE_ROOT = Path(__file__).resolve().parent.parent
for _stage in ("stage_1",):   # stages 2 and 3 are now reached over the network
    _path = str(_STAGE_ROOT / _stage)
    if _path not in sys.path:
        sys.path.insert(0, _path)

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt, Command
from langchain_google_genai import ChatGoogleGenerativeAI
from fastmcp import Client

from chatbot import answer
from config import ADMIN_SERVICE_URL, MCP_URL, MCP_SHARED_TOKEN

from helpers import within_working_hours

# ---------- State ----------

class State(TypedDict):
    user_message: str
    reservation: dict | None
    request_id: str
    admin_approved: bool
    final_answer: str
    awaiting_details: bool


# ---------- Reservation extraction ----------

_extract_llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

EXTRACT_PROMPT = f"""Extract reservation details from the user message.
Today's date is {date.today().isoformat()}.
Return ONLY valid JSON, nothing else. If a field is missing, use null.
Fields:
- name (string)
- surname (string)
- car_number (string)
- period (string, YYYY-MM-DD HH:MM-HH:MM; resolve relative dates like 'tomorrow' using today's date)

User message: {{msg}}
"""


def _extract_reservation(message: str) -> dict | None:
    """Ask the LLM to pull reservation fields out of the message."""
    response = _extract_llm.invoke(EXTRACT_PROMPT.format(msg=message))
    text = response.text if hasattr(response, "text") else str(response.content)

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None

    required = ("name", "surname", "car_number", "period")
    if all(data.get(k) for k in required):
        return {
            "name": f"{data['name']} {data['surname']}".strip(),
            "car_number": data["car_number"],
            "period": data["period"],
        }
    return None


# ---------- Booking keywords ----------

BOOK_PATTERN = re.compile(r"\b(book|reserve|reservation|booking)\b|want a spot", re.IGNORECASE)

REQUIRED_INFO = (
    "To make a reservation, please provide the following information:\n"
    "1. Name and surname\n"
    "2. Car number\n"
    "3. Reservation period (e.g. 2026-12-15 10:00-12:00)\n\n"
    "You can send all details in one message."
)


# ---------- Nodes ----------

CANCEL_PHRASES = [
    "cancel", "stop", "exit", "never mind", "nevermind", "forget it",
    "don't want", "dont want", "do not want", "no thanks",
]

def chat_node(state: State) -> dict:
    msg = state["user_message"]

    if state.get("awaiting_details") and any(p in msg.lower() for p in CANCEL_PHRASES):
        return {
            "final_answer": "Okay, the booking process was cancelled. How else can I help?",
            "awaiting_details": False,
            "reservation": None,
        }

    # 1. Try to extract reservation details
    if any(ch.isdigit() for ch in msg):
        reservation = _extract_reservation(msg)
        if reservation:
            ok, reason = within_working_hours(reservation["period"])
            if not ok:
                return {
                    "reservation": None,
                    "awaiting_details": True,
                    "final_answer": (
                        f"{reason}\n\n"
                        "Please send the details again in this format:\n"
                        "Name Surname, CarNumber, YYYY-MM-DD HH:MM-HH:MM"
                    ),
                }

            return {
                "reservation": reservation,
                "request_id": uuid.uuid4().hex,
                "awaiting_details": False,
                "final_answer": (
                    f"I have your details: {reservation['name']}, "
                    f"car {reservation['car_number']}, "
                    f"period {reservation['period']}. "
                    "Sending to administrator for approval."
                ),
            }

    # 2. Booking keyword -> ask for info
    if BOOK_PATTERN.search(msg) and not state.get("reservation"):
        return {"final_answer": REQUIRED_INFO, "awaiting_details": True}

    # 3. Already waiting for details, still incomplete
    if state.get("awaiting_details") and "?" not in msg:
        return {
            "final_answer": "I still need: name, surname, car number, and period. "
                            "Please send all in one message."
        }

    # 4. RAG fallback
    return {"final_answer": answer(msg)}


SERVICE_DOWN = "The {name} is not available right now. Please try again later."


def _call_admin_service(path: str, payload: dict) -> dict:
    """POST to the admin service (stage 2) and return its JSON answer."""
    response = httpx.post(f"{ADMIN_SERVICE_URL}{path}", json=payload, timeout=5)
    response.raise_for_status()
    return response.json()


def admin_node(state: State) -> dict:
    res, request_id = state["reservation"], state["request_id"]
    failed = {
        "admin_approved": False,
        "reservation": None,
        "final_answer": SERVICE_DOWN.format(name="administrator service"),
    }

    # Safe to run twice: LangGraph runs this node again after the admin replies,
    # and the same request_id just overwrites the same pending request.
    try:
        sent = _call_admin_service("/request", {"request_id": request_id, **res})
    except httpx.HTTPError:
        return failed

    reply = interrupt({"request": sent["message"]})   # a person types YES or NO

    try:
        outcome = _call_admin_service(
            "/decision", {"request_id": request_id, "reply": reply.get("reply", "")}
        )
    except httpx.HTTPError:
        return failed

    if outcome.get("approved"):
        return {"admin_approved": True}
    return {
        "admin_approved": False,
        "reservation": None,
        "final_answer": "Your reservation was declined by the administrator.",
    }


async def _call_mcp_recorder(res: dict) -> str:
    """Call the 'record_reservation_tool' of the MCP server (stage 3)."""
    async with Client(MCP_URL, auth=MCP_SHARED_TOKEN) as client:
        result = await client.call_tool(
            "record_reservation_tool",
            {
                "name": res["name"],
                "car_number": res["car_number"],
                "period": res["period"],
                "token": MCP_SHARED_TOKEN,
            },
        )
    return str(result.data)


def _record_via_mcp(res: dict) -> str:
    return asyncio.run(_call_mcp_recorder(res))


def record_node(state: State) -> dict:
    res = state["reservation"]
    try:
        result = _record_via_mcp(res)
    except Exception as exc:   # server down, wrong token, network error ...
        result = f"Error: {exc}"

    if result.startswith("Recorded"):
        message = (
            f"Reservation recorded successfully for {res['name']} "
            f"(car {res['car_number']}, period {res['period']})."
        )
    else:
        message = "The reservation was approved, but it could not be recorded. Please try again later."
    return {"final_answer": message, "reservation": None, "admin_approved": False}


# ---------- Routing ----------

def route(state: State) -> Literal["admin", "record", "__end__"]:
    if state.get("admin_approved"):
        return "record"
    if state.get("reservation") and not state.get("admin_approved"):
        return "admin"
    return END


# ---------- Graph ----------

builder = StateGraph(State)
builder.add_node("chat", chat_node)
builder.add_node("admin", admin_node)
builder.add_node("record", record_node)
builder.set_entry_point("chat")
builder.add_conditional_edges("chat", route)
builder.add_conditional_edges("admin", route)
builder.add_edge("record", END)

graph = builder.compile(checkpointer=MemorySaver())
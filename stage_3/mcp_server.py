import hmac
import warnings

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastmcp import FastMCP
from recorder import record_reservation, SHARED_TOKEN

if SHARED_TOKEN == "change-me":
    warnings.warn("MCP_SHARED_TOKEN is not set: using the default token. Set it in .env.")

mcp = FastMCP("ParkingRecorder")

@mcp.tool()
def record_reservation_tool(name: str, car_number: str, period: str, token: str) -> str:
    """Write a confirmed reservation to the text file."""
    return record_reservation(name, car_number, period, token)

mcp_app = mcp.http_app(path="/")
api = FastAPI(lifespan=mcp_app.lifespan)

@api.middleware("http")
async def require_bearer_token(request, call_next):
    """Layer 1: every request to /mcp must carry 'Authorization: Bearer <token>'."""
    if request.url.path.startswith("/mcp"):
        sent = request.headers.get("authorization", "")
        if not hmac.compare_digest(sent, f"Bearer {SHARED_TOKEN}"):
            return JSONResponse({"detail": "Unauthorized"}, status_code=401)
    return await call_next(request)

@api.get("/api/status")
def status():
    return {"status": "ok"}

api.mount("/mcp", mcp_app)

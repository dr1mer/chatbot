from fastapi import FastAPI
from fastmcp import FastMCP
from recorder import record_reservation

mcp = FastMCP("ParkingRecorder")

@mcp.tool()
def record_reservation_tool(name: str, car_number: str, period: str, token: str) -> str:
    """Write a confirmed reservation to the text file."""
    return record_reservation(name, car_number, period, token)

mcp_app = mcp.http_app(path="/")
api = FastAPI(lifespan=mcp_app.lifespan)

@api.get("/api/status")
def status():
    return {"status": "ok"}

api.mount("/mcp", mcp_app)
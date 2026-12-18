import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
WEAVIATE_COLLECTION = "ParkingInfo"

# Services used by the full pipeline
ADMIN_SERVICE_URL = os.getenv("ADMIN_SERVICE_URL", "http://127.0.0.1:8000")
MCP_URL = os.getenv("MCP_URL", "http://127.0.0.1:8001/mcp/")
MCP_SHARED_TOKEN = os.getenv("MCP_SHARED_TOKEN", "change-me")
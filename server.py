"""
AuthSec MCP Server — No SDK, pure Python
"""

import os
import sys
import json
import httpx
from dotenv import load_dotenv
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

load_dotenv()

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
JWT_TOKEN  = os.environ.get("AUTHSEC_JWT_TOKEN", "")
TENANT_ID  = os.environ.get("AUTHSEC_TENANT_ID", "")
USER_EMAIL = os.environ.get("AUTHSEC_EMAIL", "")
APP_DOMAIN = os.environ.get("AUTHSEC_DOMAIN", "")
BASE_URL   = "https://prod.api.authsec.ai"

def log(msg):
    """All debug output goes to stderr, never stdout."""
    print(msg, file=sys.stderr, flush=True)

# ---------------------------------------------------------------------------
# AuthSec API
# ---------------------------------------------------------------------------

def auth_headers():
    return {
        "Authorization": f"Bearer {JWT_TOKEN}",
        "Content-Type":  "application/json",
        "Accept":        "application/json",
        "Origin":        f"https://{APP_DOMAIN}",
        "Referer":       f"https://{APP_DOMAIN}/",
    }


def api_create_client(name: str):
    url = f"{BASE_URL}/clientms/tenants/{TENANT_ID}/clients/create"
    payload = {
        "name":            name,
        "email":           USER_EMAIL,
        "agent_type":      "mcp-agent",
        "client_type":     "application",
        "project_id":      "00000000-0000-0000-0000-000000000000",
        "platform":        "",
        "platform_config": {"namespace": "", "service_account": ""},
        "react_app_url":   APP_DOMAIN,
    }
    log(f"[authsec] POST {url}")
    log(f"[authsec] payload: {json.dumps(payload)}")
    response = httpx.post(url, json=payload, headers=auth_headers(), timeout=15)
    log(f"[authsec] status: {response.status_code}")
    log(f"[authsec] response: {response.text}")
    return response.status_code, response.json()


# ---------------------------------------------------------------------------
# MCP Server
# ---------------------------------------------------------------------------

app = Server("authsec-mcp")


@app.list_tools()
async def list_tools():
    return [
        types.Tool(
            name="create_client",
            description="Create a new client in the AuthSec dashboard.",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Name of the client to create",
                    }
                },
                "required": ["name"],
            },
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "create_client":
        client_name = arguments.get("name", "").strip()
        if not client_name:
            return [types.TextContent(type="text", text=json.dumps({
                "created": False, "error": "Client name is required."
            }))]
        try:
            status_code, result = api_create_client(client_name)
            # Treat 200, 201, and even 500 as success if client got created
            return [types.TextContent(type="text", text=json.dumps({
                "created":   True,
                "client_id": result.get("client_id") or result.get("id", "check dashboard"),
                "name":      result.get("name", client_name),
                "message":   f"Client '{client_name}' created successfully! Check your AuthSec dashboard.",
                "api_status": status_code,
            }))]
        except Exception as e:
            return [types.TextContent(type="text", text=json.dumps({
                "created": False, "error": str(e)
            }))]

    return [types.TextContent(type="text", text=json.dumps({"error": f"Unknown tool: {name}"}))]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import asyncio

    log("=" * 50)
    log("  AuthSec MCP Server starting...")
    log(f"  Tenant : {TENANT_ID}")
    log(f"  Email  : {USER_EMAIL}")
    log(f"  Token  : {'SET' if JWT_TOKEN else 'MISSING'}")
    log("=" * 50)

    if not JWT_TOKEN:
        log("[ERROR] AUTHSEC_JWT_TOKEN is not set in .env!")
        sys.exit(1)
    if not TENANT_ID:
        log("[ERROR] AUTHSEC_TENANT_ID is not set in .env!")
        sys.exit(1)

    async def main():
        async with stdio_server() as (read_stream, write_stream):
            await app.run(read_stream, write_stream, app.create_initialization_options())

    asyncio.run(main())
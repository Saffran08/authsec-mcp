"""
AuthSec MCP Server — No SDK, pure Python
Tools: clients, permissions, resources, roles, scopes (admin + end user)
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

# ──────────────────────────────────────────────
# Config
# ──────────────────────────────────────────────
BASE_URL   = "https://prod.api.authsec.ai"
TOKEN      = os.getenv("AUTHSEC_JWT_TOKEN", "")
TENANT_ID  = os.getenv("AUTHSEC_TENANT_ID", "")
CLIENT_ID  = os.getenv("AUTHSEC_CLIENT_ID", "")
PROJECT_ID = "00000000-0000-0000-0000-000000000000"

def log(tag, status, body):
    print(f"[authsec:{tag}] status={status} body={body}", file=sys.stderr)

def headers():
    return {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type":  "application/json",
        "Accept":        "application/json",
    }

print("=" * 50,                         file=sys.stderr)
print("AuthSec MCP Server starting...", file=sys.stderr)
print(f"Tenant : {TENANT_ID}",          file=sys.stderr)
print(f"Token  : {'SET' if TOKEN else 'MISSING'}", file=sys.stderr)
print("=" * 50,                         file=sys.stderr)

# ──────────────────────────────────────────────
# API — Clients
# ──────────────────────────────────────────────
def api_create_client(name):
    payload = {"name": name, "tenant_id": TENANT_ID}
    r = httpx.post(
        f"{BASE_URL}/clientms/clients/register",
        headers=headers(), json=payload, timeout=10
    )
    log("create_client", r.status_code, r.text)
    return r.status_code, r.json()

def api_list_clients():
    r = httpx.get(
        f"{BASE_URL}/clientms/tenants/{TENANT_ID}/clients/getClients",
        headers=headers(),
        params={"active_only": "false", "page": 1, "limit": 10},
        timeout=10
    )
    log("list_clients", r.status_code, r.text)
    return r.status_code, r.json()

def api_delete_client(client_id):
    payload = {
        "tenant_id":  TENANT_ID,
        "client_id":  client_id,
        "project_id": PROJECT_ID,
    }
    r = httpx.post(
        f"{BASE_URL}/clientms/tenants/{TENANT_ID}/clients/delete-complete",
        headers=headers(), json=payload, timeout=10
    )
    log("delete_client", r.status_code, r.text)
    return r.status_code, r.json()

# ──────────────────────────────────────────────
# API — Admin Permissions & Resources
# ──────────────────────────────────────────────
def api_list_admin_permissions():
    r = httpx.get(
        f"{BASE_URL}/uflow/admin/permissions",
        headers=headers(), timeout=10
    )
    log("list_admin_permissions", r.status_code, r.text)
    return r.status_code, r.json()

def api_list_admin_resources():
    r = httpx.get(
        f"{BASE_URL}/uflow/admin/permissions/resources",
        headers=headers(), timeout=10
    )
    log("list_admin_resources", r.status_code, r.text)
    return r.status_code, r.json()

def api_create_admin_permission(resource, action, description=""):
    payload = {
        "resource":    resource,
        "action":      action,
        "description": description,
        "tenant_id":   TENANT_ID,
        "client_id":   CLIENT_ID,
        "project_id":  PROJECT_ID,
    }
    r = httpx.post(
        f"{BASE_URL}/uflow/admin/permissions",
        headers=headers(), json=payload, timeout=10
    )
    log("create_admin_permission", r.status_code, r.text)
    return r.status_code, r.json()

# ──────────────────────────────────────────────
# API — End User Permissions & Resources
# ──────────────────────────────────────────────
def api_list_user_permissions():
    r = httpx.get(
        f"{BASE_URL}/uflow/user/rbac/permissions",
        headers=headers(), timeout=10
    )
    log("list_user_permissions", r.status_code, r.text)
    return r.status_code, r.json()

def api_list_user_resources():
    r = httpx.get(
        f"{BASE_URL}/uflow/user/rbac/permissions/resources",
        headers=headers(),
        params={"tenant_id": TENANT_ID},
        timeout=10
    )
    log("list_user_resources", r.status_code, r.text)
    return r.status_code, r.json()

def api_create_user_permission(resource, action, description=""):
    payload = {
        "resource":    resource,
        "action":      action,
        "description": description,
        "tenant_id":   TENANT_ID,
        "client_id":   CLIENT_ID,
        "project_id":  PROJECT_ID,
    }
    r = httpx.post(
        f"{BASE_URL}/uflow/user/rbac/permissions",
        headers=headers(), json=payload, timeout=10
    )
    log("create_user_permission", r.status_code, r.text)
    return r.status_code, r.json()

# ──────────────────────────────────────────────
# API — Admin Roles
# ──────────────────────────────────────────────
def api_list_admin_roles():
    r = httpx.get(
        f"{BASE_URL}/uflow/admin/roles/{TENANT_ID}",
        headers=headers(), timeout=10
    )
    log("list_admin_roles", r.status_code, r.text)
    return r.status_code, r.json()

def api_create_admin_role(name, permission_ids):
    payload = {
        "name":           name,
        "permission_ids": permission_ids,
        "tenant_id":      TENANT_ID,
        "client_id":      CLIENT_ID,
        "project_id":     PROJECT_ID,
    }
    r = httpx.post(
        f"{BASE_URL}/uflow/admin/roles",
        headers=headers(), json=payload, timeout=10
    )
    log("create_admin_role", r.status_code, r.text)
    return r.status_code, r.json()

# ──────────────────────────────────────────────
# API — End User Roles
# ──────────────────────────────────────────────
def api_list_user_roles():
    r = httpx.get(
        f"{BASE_URL}/uflow/user/rbac/roles",
        headers=headers(), timeout=10
    )
    log("list_user_roles", r.status_code, r.text)
    return r.status_code, r.json()

def api_create_user_role(name, permission_ids):
    payload = {
        "name":           name,
        "permission_ids": permission_ids,
        "tenant_id":      TENANT_ID,
        "client_id":      CLIENT_ID,
        "project_id":     PROJECT_ID,
    }
    r = httpx.post(
        f"{BASE_URL}/uflow/user/rbac/roles",
        headers=headers(), json=payload, timeout=10
    )
    log("create_user_role", r.status_code, r.text)
    return r.status_code, r.json()

# ──────────────────────────────────────────────
# API — Admin Scopes
# ──────────────────────────────────────────────
def api_list_admin_scopes():
    r = httpx.get(
        f"{BASE_URL}/uflow/admin/scopes/mappings",
        headers=headers(), timeout=10
    )
    log("list_admin_scopes", r.status_code, r.text)
    return r.status_code, r.json()

def api_create_admin_scope(scope_name, resources):
    payload = {
        "scope_name": scope_name,
        "resources":  resources,
        "tenant_id":  TENANT_ID,
    }
    r = httpx.post(
        f"{BASE_URL}/uflow/admin/scopes",
        headers=headers(), json=payload, timeout=10
    )
    log("create_admin_scope", r.status_code, r.text)
    return r.status_code, r.json()

# ──────────────────────────────────────────────
# API — End User Scopes
# ──────────────────────────────────────────────
def api_list_user_scopes():
    r = httpx.get(
        f"{BASE_URL}/uflow/user/scopes/mappings",
        headers=headers(), timeout=10
    )
    log("list_user_scopes", r.status_code, r.text)
    return r.status_code, r.json()

def api_create_user_scope(scope_name, resources):
    payload = {
        "scope_name": scope_name,
        "resources":  resources,
        "tenant_id":  TENANT_ID,
        "client_id":  CLIENT_ID,
        "project_id": PROJECT_ID,
    }
    r = httpx.post(
        f"{BASE_URL}/uflow/user/scopes",
        headers=headers(), json=payload, timeout=10
    )
    log("create_user_scope", r.status_code, r.text)
    return r.status_code, r.json()

# ──────────────────────────────────────────────
# Helper — resolve permission strings to IDs
# ──────────────────────────────────────────────
def resolve_admin_permission_ids(permission_strings):
    """Given ['users:read', 'roles:manage'], return matching IDs from admin permissions."""
    _, all_perms = api_list_admin_permissions()
    lookup = {p["full_permission_string"]: p["id"] for p in all_perms if "full_permission_string" in p}
    ids, missing = [], []
    for ps in permission_strings:
        if ps in lookup:
            ids.append(lookup[ps])
        else:
            missing.append(ps)
    return ids, missing

def resolve_user_permission_ids(permission_strings):
    """Given ['document:read', 'file:write'], return matching IDs from user permissions."""
    _, all_perms = api_list_user_permissions()
    lookup = {p["full_permission_string"]: p["id"] for p in all_perms if "full_permission_string" in p}
    ids, missing = [], []
    for ps in permission_strings:
        if ps in lookup:
            ids.append(lookup[ps])
        else:
            missing.append(ps)
    return ids, missing

# ──────────────────────────────────────────────
# MCP Server
# ──────────────────────────────────────────────
app = Server("authsec-mcp")

@app.list_tools()
async def list_tools():
    return [
        # ── Clients ──────────────────────────
        types.Tool(
            name="create_client",
            description="Create a new client in the AuthSec dashboard.",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Client name"}
                },
                "required": ["name"]
            }
        ),
        types.Tool(
            name="list_clients",
            description="List all clients registered in AuthSec with full details.",
            inputSchema={"type": "object", "properties": {}}
        ),
        types.Tool(
            name="delete_client",
            description="Permanently delete a client from AuthSec by client_id.",
            inputSchema={
                "type": "object",
                "properties": {
                    "client_id": {"type": "string", "description": "The client_id to delete"}
                },
                "required": ["client_id"]
            }
        ),

        # ── Admin Permissions & Resources ────
        types.Tool(
            name="list_admin_permissions",
            description="List all admin-level permissions in the AuthSec dashboard.",
            inputSchema={"type": "object", "properties": {}}
        ),
        types.Tool(
            name="list_admin_resources",
            description="List all admin-level resources available in AuthSec.",
            inputSchema={"type": "object", "properties": {}}
        ),
        types.Tool(
            name="create_admin_permission",
            description="Create a new admin permission by specifying a resource and action.",
            inputSchema={
                "type": "object",
                "properties": {
                    "resource":    {"type": "string", "description": "Resource name (e.g. 'invoices')"},
                    "action":      {"type": "string", "description": "Action (e.g. 'read', 'write', 'delete')"},
                    "description": {"type": "string", "description": "Optional description"}
                },
                "required": ["resource", "action"]
            }
        ),

        # ── End User Permissions & Resources ─
        types.Tool(
            name="list_user_permissions",
            description="List all end-user (customer identity) permissions in AuthSec.",
            inputSchema={"type": "object", "properties": {}}
        ),
        types.Tool(
            name="list_user_resources",
            description="List all end-user (customer identity) resources in AuthSec.",
            inputSchema={"type": "object", "properties": {}}
        ),
        types.Tool(
            name="create_user_permission",
            description="Create a new end-user permission by specifying a resource and action.",
            inputSchema={
                "type": "object",
                "properties": {
                    "resource":    {"type": "string", "description": "Resource name (e.g. 'document')"},
                    "action":      {"type": "string", "description": "Action (e.g. 'read', 'write')"},
                    "description": {"type": "string", "description": "Optional description"}
                },
                "required": ["resource", "action"]
            }
        ),

        # ── Admin Roles ──────────────────────
        types.Tool(
            name="list_admin_roles",
            description="List all admin roles and their mapped permissions in AuthSec.",
            inputSchema={"type": "object", "properties": {}}
        ),
        types.Tool(
            name="create_admin_role",
            description="Create a new admin role and map permissions to it using permission strings like 'users:read'.",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Role name (e.g. 'manager')"},
                    "permissions": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of permission strings (e.g. ['users:read', 'roles:manage'])"
                    }
                },
                "required": ["name", "permissions"]
            }
        ),

        # ── End User Roles ───────────────────
        types.Tool(
            name="list_user_roles",
            description="List all end-user (customer identity) roles and their mapped permissions in AuthSec.",
            inputSchema={"type": "object", "properties": {}}
        ),
        types.Tool(
            name="create_user_role",
            description="Create a new end-user role and map permissions to it using permission strings like 'document:read'.",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Role name (e.g. 'viewer')"},
                    "permissions": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of permission strings (e.g. ['document:read', 'file:write'])"
                    }
                },
                "required": ["name", "permissions"]
            }
        ),

        # ── Admin Scopes ─────────────────────
        types.Tool(
            name="list_admin_scopes",
            description="List all admin RBAC scope mappings (scope name to resources).",
            inputSchema={"type": "object", "properties": {}}
        ),
        types.Tool(
            name="create_admin_scope",
            description="Create an admin RBAC scope with a name and list of resources.",
            inputSchema={
                "type": "object",
                "properties": {
                    "scope_name": {"type": "string", "description": "Scope name (e.g. 'access')"},
                    "resources":  {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of resource names (e.g. ['users', 'roles'])"
                    }
                },
                "required": ["scope_name", "resources"]
            }
        ),

        # ── End User Scopes ──────────────────
        types.Tool(
            name="list_user_scopes",
            description="List all end-user RBAC scope mappings (scope name to resources).",
            inputSchema={"type": "object", "properties": {}}
        ),
        types.Tool(
            name="create_user_scope",
            description="Create an end-user RBAC scope with a name and list of resources.",
            inputSchema={
                "type": "object",
                "properties": {
                    "scope_name": {"type": "string", "description": "Scope name (e.g. 'panel')"},
                    "resources":  {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of resource names (e.g. ['document', 'file'])"
                    }
                },
                "required": ["scope_name", "resources"]
            }
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict):

    # ── Clients ──────────────────────────────────────────────────────────────
    if name == "create_client":
        client_name = arguments.get("name", "").strip()
        if not client_name:
            return [types.TextContent(type="text", text=json.dumps({
                "created": False, "error": "Client name is required."
            }))]
        status_code, result = api_create_client(client_name)
        return [types.TextContent(type="text", text=json.dumps({
            "created":    True,
            "client_id":  result.get("client_id") or result.get("id", "check dashboard"),
            "name":       result.get("name", client_name),
            "message":    f"Client '{client_name}' created successfully! Check your AuthSec dashboard.",
            "api_status": status_code,
        }))]

    if name == "list_clients":
        status_code, result = api_list_clients()
        clients = result.get("clients", [])
        formatted = []
        for c in clients:
            formatted.append({
                "name":             c.get("name"),
                "client_id":        c.get("client_id"),
                "org_id":           c.get("tenant_id"),
                "hydra_client_id":  c.get("hydra_client_id"),
                "email":            c.get("email"),
                "type":             c.get("type"),
                "active":           c.get("active"),
                "mfa_enabled":      c.get("mfa_enabled"),
                "oidc_enabled":     c.get("oidc_enabled"),
                "created_at":       c.get("created_at"),
                "updated_at":       c.get("updated_at"),
            })
        return [types.TextContent(type="text", text=json.dumps({
            "total": len(formatted), "clients": formatted
        }))]

    if name == "delete_client":
        client_id = arguments.get("client_id", "").strip()
        if not client_id:
            return [types.TextContent(type="text", text=json.dumps({
                "deleted": False, "error": "client_id is required."
            }))]
        status_code, result = api_delete_client(client_id)
        return [types.TextContent(type="text", text=json.dumps({
            "deleted":    True,
            "client_id":  client_id,
            "message":    result.get("message", "Client deleted successfully."),
            "api_status": status_code,
        }))]

    # ── Admin Permissions & Resources ────────────────────────────────────────
    if name == "list_admin_permissions":
        status_code, result = api_list_admin_permissions()
        return [types.TextContent(type="text", text=json.dumps({
            "total": len(result), "permissions": result
        }))]

    if name == "list_admin_resources":
        status_code, result = api_list_admin_resources()
        return [types.TextContent(type="text", text=json.dumps(result))]

    if name == "create_admin_permission":
        resource    = arguments.get("resource", "").strip()
        action      = arguments.get("action", "").strip()
        description = arguments.get("description", "")
        if not resource or not action:
            return [types.TextContent(type="text", text=json.dumps({
                "created": False, "error": "resource and action are required."
            }))]
        status_code, result = api_create_admin_permission(resource, action, description)
        return [types.TextContent(type="text", text=json.dumps({
            "created":              True,
            "id":                   result.get("id"),
            "full_permission_string": result.get("full_string", f"{resource}.{action}"),
            "message":              f"Admin permission '{resource}:{action}' created successfully."
        }))]

    # ── End User Permissions & Resources ─────────────────────────────────────
    if name == "list_user_permissions":
        status_code, result = api_list_user_permissions()
        return [types.TextContent(type="text", text=json.dumps({
            "total": len(result), "permissions": result
        }))]

    if name == "list_user_resources":
        status_code, result = api_list_user_resources()
        return [types.TextContent(type="text", text=json.dumps(result))]

    if name == "create_user_permission":
        resource    = arguments.get("resource", "").strip()
        action      = arguments.get("action", "").strip()
        description = arguments.get("description", "")
        if not resource or not action:
            return [types.TextContent(type="text", text=json.dumps({
                "created": False, "error": "resource and action are required."
            }))]
        status_code, result = api_create_user_permission(resource, action, description)
        return [types.TextContent(type="text", text=json.dumps({
            "created":                True,
            "id":                     result.get("id"),
            "full_permission_string": result.get("full_string", f"{resource}.{action}"),
            "message":                f"User permission '{resource}:{action}' created successfully."
        }))]

    # ── Admin Roles ───────────────────────────────────────────────────────────
    if name == "list_admin_roles":
        status_code, result = api_list_admin_roles()
        return [types.TextContent(type="text", text=json.dumps({
            "total": len(result), "roles": result
        }))]

    if name == "create_admin_role":
        role_name    = arguments.get("name", "").strip()
        perm_strings = arguments.get("permissions", [])
        if not role_name or not perm_strings:
            return [types.TextContent(type="text", text=json.dumps({
                "created": False, "error": "name and permissions are required."
            }))]
        perm_ids, missing = resolve_admin_permission_ids(perm_strings)
        if missing:
            return [types.TextContent(type="text", text=json.dumps({
                "created": False,
                "error":   f"Could not find these permissions: {missing}. Use list_admin_permissions to see available ones."
            }))]
        status_code, result = api_create_admin_role(role_name, perm_ids)
        return [types.TextContent(type="text", text=json.dumps({
            "created":          True,
            "id":               result.get("id"),
            "name":             result.get("name", role_name),
            "permissions_count": result.get("permissions_count", len(perm_ids)),
            "message":          f"Admin role '{role_name}' created successfully."
        }))]

    # ── End User Roles ────────────────────────────────────────────────────────
    if name == "list_user_roles":
        status_code, result = api_list_user_roles()
        return [types.TextContent(type="text", text=json.dumps({
            "total": len(result), "roles": result
        }))]

    if name == "create_user_role":
        role_name    = arguments.get("name", "").strip()
        perm_strings = arguments.get("permissions", [])
        if not role_name or not perm_strings:
            return [types.TextContent(type="text", text=json.dumps({
                "created": False, "error": "name and permissions are required."
            }))]
        perm_ids, missing = resolve_user_permission_ids(perm_strings)
        if missing:
            return [types.TextContent(type="text", text=json.dumps({
                "created": False,
                "error":   f"Could not find these permissions: {missing}. Use list_user_permissions to see available ones."
            }))]
        status_code, result = api_create_user_role(role_name, perm_ids)
        return [types.TextContent(type="text", text=json.dumps({
            "created":           True,
            "id":                result.get("id"),
            "name":              result.get("name", role_name),
            "permissions_count": result.get("permissions_count", len(perm_ids)),
            "message":           f"User role '{role_name}' created successfully."
        }))]

    # ── Admin Scopes ──────────────────────────────────────────────────────────
    if name == "list_admin_scopes":
        status_code, result = api_list_admin_scopes()
        return [types.TextContent(type="text", text=json.dumps({
            "total": len(result), "scopes": result
        }))]

    if name == "create_admin_scope":
        scope_name = arguments.get("scope_name", "").strip()
        resources  = arguments.get("resources", [])
        if not scope_name or not resources:
            return [types.TextContent(type="text", text=json.dumps({
                "created": False, "error": "scope_name and resources are required."
            }))]
        status_code, result = api_create_admin_scope(scope_name, resources)
        return [types.TextContent(type="text", text=json.dumps({
            "created":    True,
            "scope_name": scope_name,
            "resources":  resources,
            "message":    result.get("message", "Admin scope created successfully.")
        }))]

    # ── End User Scopes ───────────────────────────────────────────────────────
    if name == "list_user_scopes":
        status_code, result = api_list_user_scopes()
        return [types.TextContent(type="text", text=json.dumps({
            "total": len(result), "scopes": result
        }))]

    if name == "create_user_scope":
        scope_name = arguments.get("scope_name", "").strip()
        resources  = arguments.get("resources", [])
        if not scope_name or not resources:
            return [types.TextContent(type="text", text=json.dumps({
                "created": False, "error": "scope_name and resources are required."
            }))]
        status_code, result = api_create_user_scope(scope_name, resources)
        return [types.TextContent(type="text", text=json.dumps({
            "created":    True,
            "scope_name": scope_name,
            "resources":  resources,
            "message":    result.get("message", "User scope created successfully.")
        }))]

    # ── Unknown tool ──────────────────────────────────────────────────────────
    return [types.TextContent(type="text", text=json.dumps({
        "error": f"Unknown tool: {name}"
    }))]


# ──────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────
async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
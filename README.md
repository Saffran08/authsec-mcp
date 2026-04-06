# AuthSec MCP Server

A Model Context Protocol (MCP) server that connects **Claude Desktop** to the **AuthSec dashboard**, letting you manage clients using plain English.

## What it does

Instead of clicking through the AuthSec dashboard, you just type in Claude Desktop:

> `create a client named "Sales Agent"`

And Claude creates the client automatically.

---

## Tools Available

| Tool | Description |
|------|-------------|
| `create_client` | Creates a new client in your AuthSec dashboard |

> More tools coming soon (list clients, delete client, create user, assign roles)

---

## Requirements

- Python 3.11+
- Claude Desktop
- An AuthSec account with a valid JWT token

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/Saffran08/authsec-mcp.git
cd authsec-mcp
```

### 2. Install dependencies

```bash
py -3.11 -m pip install -r requirements.txt
```

### 3. Configure environment variables

Copy the example env file and fill in your values:

```bash
copy .env.example .env
```

Edit `.env` with your AuthSec credentials:

```env
AUTHSEC_JWT_TOKEN=your_jwt_token_here
AUTHSEC_TENANT_ID=your_tenant_id_here
AUTHSEC_EMAIL=your_email_here
AUTHSEC_DOMAIN=your_domain.app.authsec.ai
```

**How to get your JWT token:**
1. Log into your AuthSec dashboard
2. Open DevTools (F12) → Network tab
3. Click any action on the dashboard
4. Find any API request → copy the `Authorization` header value (without the `Bearer ` prefix)

> **Note:** JWT tokens expire. You will need to refresh this token periodically.

### 4. Test the server manually

```bash
py -3.11 server.py
```

You should see:
```
==================================================
  AuthSec MCP Server starting...
  Tenant : your-tenant-id
  Email  : your-email
  Token  : SET
==================================================
```

If it hangs after this — that's correct. It's waiting for Claude Desktop.

### 5. Configure Claude Desktop

Open your Claude Desktop config file:

```
C:\Users\<YourName>\AppData\Roaming\Claude\claude_desktop_config.json
```

Add the `mcpServers` section (keep any existing content):

```json
{
  "mcpServers": {
    "authsec-mcp": {
      "command": "py",
      "args": ["-3.11", "C:/Users/<YourName>/authsec-mcp/server.py"],
      "cwd": "C:/Users/<YourName>/authsec-mcp"
    }
  }
}
```

Replace `<YourName>` with your actual Windows username.

### 6. Restart Claude Desktop

Fully quit Claude Desktop from the system tray, then reopen it.

---

## Usage

In a new Claude Desktop chat, type:

```
create a client named "My App"
```

Claude will use the `authsec-mcp` tool and confirm once the client appears in your dashboard.

---

## Project Structure

```
authsec-mcp/
├── server.py          # MCP server — main file
├── requirements.txt   # Python dependencies
├── .env.example       # Environment variable template
├── .gitignore         # Keeps secrets out of git
└── README.md          # This file
```

---

## Security

- **Never commit your `.env` file** — it contains your JWT token
- The `.gitignore` in this repo excludes `.env` automatically
- Rotate your JWT token if you accidentally expose it

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `Server disconnected` in Claude Desktop | Check the path in `claude_desktop_config.json` matches where your files are |
| `Token : MISSING` | Your `.env` file is not being found — make sure it's in the same folder as `server.py` |
| Client created in dashboard but Claude says error | This is a known AuthSec API quirk — the client was created successfully, ignore the warning |
| JWT token errors | Your token has expired — get a fresh one from DevTools |

---

## License

MIT
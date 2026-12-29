import json
import urllib.request
import urllib.error

BASE_URL = "http://127.0.0.1:8000/mcp"
session_id = None
req_id = 0

def rpc(method, params=None, is_notif=False):
    global session_id, req_id
    payload = {"jsonrpc": "2.0", "method": method}
    if not is_notif:
        req_id += 1
        payload["id"] = req_id
    if params is not None:
        payload["params"] = params
    data = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if session_id:
        headers["Mcp-Session-Id"] = session_id
    req = urllib.request.Request(BASE_URL, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            sid = resp.headers.get("Mcp-Session-Id")
            if sid:
                session_id = sid
            body = resp.read().decode("utf-8", errors="replace")
            if not body.strip():
                return None
            if body.lstrip().startswith("event:") or body.lstrip().startswith("data:"):
                for line in body.splitlines():
                    if line.startswith("data:"):
                        return json.loads(line[5:].strip())
            return json.loads(body)
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        print(f"HTTP_ERR {e.code} on {method}: {err_body[:500]}")
        return None

init = rpc("initialize", {
    "protocolVersion": "2025-03-26",
    "capabilities": {},
    "clientInfo": {"name": "ge124-client", "version": "1.0"}
})
print("INIT:", json.dumps(init)[:300] if init else None, "SID:", session_id)
rpc("notifications/initialized", {}, is_notif=True)

tools = rpc("tools/list", {})
tool_list = tools.get("result", {}).get("tools", []) if tools else []
print("INITIAL_TOOLS:", [t["name"] for t in tool_list])
for t in tool_list:
    print("  TOOL_SCHEMA:", t["name"], json.dumps(t.get("inputSchema", {}))[:200])

def call_tool(name, args=None):
    res = rpc("tools/call", {"name": name, "arguments": args or {}})
    if not res:
        return None
    if "error" in res:
        print(f"TOOL_ERR {name}:", res["error"])
        return None
    content = res.get("result", {}).get("content", [])
    texts = [c.get("text", "") for c in content if c.get("type") == "text"]
    return chr(10).join(texts)

if any(t["name"] == "list_toolsets" for t in tool_list):
    ts = call_tool("list_toolsets", {})
    fab_lines = [l for l in (ts or "").splitlines() if "fab" in l.lower()]
    print("FAB_TOOLSETS:", fab_lines[:15])
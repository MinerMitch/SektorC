import json
import urllib.request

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
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if session_id:
        headers["Mcp-Session-Id"] = session_id
    req = urllib.request.Request(BASE_URL, data=data, headers=headers, method="POST")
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

def call_fab(tool_name, args):
    res = rpc("tools/call", {"name": "call_tool", "arguments": {
        "toolset_name": "FabToolset.FabToolset",
        "tool_name": tool_name,
        "arguments": args
    }})
    content = res.get("result", {}).get("content", [])
    return chr(10).join(c.get("text", "") for c in content if c.get("type") == "text")

rpc("initialize", {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "ge124", "version": "1.0"}})
rpc("notifications/initialized", {}, is_notif=True)

queries = [
    ("City Sample Vehicles", {"keywords": "City Sample Vehicles", "bFreeOnly": True, "count": 4}),
    ("City Sample Crowds", {"keywords": "City Sample Crowds", "bFreeOnly": True, "count": 4}),
    ("European Hornbeam", {"keywords": "Megascans Trees European Hornbeam", "bFreeOnly": True, "count": 4}),
    ("European Black Alder", {"keywords": "Megascans Trees European Black Alder", "bFreeOnly": True, "count": 4}),
    ("Megascans Meadow Grass", {"keywords": "Megascans Meadow", "bFreeOnly": True, "count": 4}),
    ("European Building Free", {"keywords": "City Sample Buildings", "bFreeOnly": True, "count": 4}),
]
for label, q in queries:
    print(f"=== FAB: {label} ===")
    r = call_fab("SearchFabListings", q)
    try:
        j = json.loads(r)
        for item in j.get("results", [])[:3]:
            print(f"  FREE={item.get('free')} | {item.get('title')} | by {item.get('seller')} | URL={item.get('fabUrl')} | ID={item.get('listingId')}")
    except Exception:
        print("  RAW:", (r or "")[:400])
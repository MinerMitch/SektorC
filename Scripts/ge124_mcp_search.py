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
    with urllib.request.urlopen(req, timeout=120) as resp:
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

def call_meta(name, args):
    res = rpc("tools/call", {"name": name, "arguments": args})
    content = res.get("result", {}).get("content", [])
    return chr(10).join(c.get("text", "") for c in content if c.get("type") == "text")

def call_fab(tool_name, args):
    return call_meta("call_tool", {
        "toolset_name": "FabToolset.FabToolset",
        "tool_name": tool_name,
        "arguments": args
    })

rpc("initialize", {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "ge124", "version": "1.0"}})
rpc("notifications/initialized", {}, is_notif=True)

desc_raw = call_meta("describe_toolsets", {"toolset_names": ["FabToolset.FabToolset"], "include_schemas": True})
desc = json.loads(desc_raw)
ts = desc["toolsets"]["FabToolset.FabToolset"]
print("=== FAB TOOLS & INPUT KEYS ===")
for t in ts.get("tools", []):
    props = list(t.get("inputSchema", {}).get("properties", {}).keys())
    req = t.get("inputSchema", {}).get("required", [])
    print(f"  {t['name']}: props={props} req={req}")

print("=== SEARCH MY LIBRARY ===")
mylib = call_fab("SearchFabMyLibrary", {})
print(mylib[:2500])

queries = [
    ("City Sample Vehicles", {"Query": "City Sample Vehicles", "bFreeOnly": True}),
    ("City Sample Crowds", {"Query": "City Sample Crowds", "bFreeOnly": True}),
    ("European Hornbeam", {"Query": "Megascans Trees European Hornbeam", "bFreeOnly": True}),
    ("European Black Alder", {"Query": "Megascans Trees European Black Alder", "bFreeOnly": True}),
    ("Megascans Meadow Grass", {"Query": "Megascans Grass", "bFreeOnly": True}),
    ("European Building Free", {"Query": "European Building", "bFreeOnly": True}),
]
for label, q in queries:
    print(f"=== SEARCH: {label} ===")
    r = call_fab("SearchFabListings", q)
    try:
        j = json.loads(r)
        for item in j.get("results", [])[:4]:
            print(f"  ID={item.get('listingId')} | FREE={item.get('free')} | TITLE={item.get('title')} | SELLER={item.get('seller')} | URL={item.get('fabUrl')}")
            for opt in item.get("installOptions", [])[:2]:
                print("    OPT:", json.dumps(opt)[:260])
    except Exception:
        print("  RAW:", (r or "")[:600])
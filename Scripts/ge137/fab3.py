import json, urllib.request
BASE_URL = "http://127.0.0.1:8000/mcp"
session_id = None
req_id = 0
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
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
    with urllib.request.urlopen(req, timeout=180) as resp:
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
rpc("initialize", {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "ge137", "version": "1.0"}})
rpc("notifications/initialized", {}, is_notif=True)
desc_raw = call_meta("describe_toolsets", {"toolset_names": ["FabToolset.FabToolset"], "include_schemas": True})
desc = json.loads(desc_raw)
for t in desc["toolsets"]["FabToolset.FabToolset"].get("tools", []):
    if "Install" in t["name"] or "Details" in t["name"]:
        P(t["name"])
        P(t.get("description", "")[:1500])
        P(json.dumps(t.get("inputSchema", {}), indent=1)[:3000])
def call_fab(tool_name, args):
    return call_meta("call_tool", {"toolset_name": "FabToolset.FabToolset", "tool_name": tool_name, "arguments": args})
for lid, name in [("f87364c9-10a2-4834-8566-a0291c717758","Norway Spruce"), ("81bc7ba6-4686-4f94-9d2b-83eb1fdc4079","Common Hazel"), ("a2b04e81-5075-479f-a9d2-4940022f330a","Baltic Pine")]:
    P("=== DETAILS", name)
    P((call_fab("GetFabListingDetails", {"listingId": lid}) or "")[:2500])
open(r"D:\SektorC\Scripts\ge137\fab3.txt","w",encoding="utf-8").write("\n".join(OUT))

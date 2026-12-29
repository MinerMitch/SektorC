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
def call_fab(tool_name, args):
    return call_meta("call_tool", {"toolset_name": "FabToolset.FabToolset", "tool_name": tool_name, "arguments": args})
def unwrap(r):
    try:
        j = json.loads(r)
        if isinstance(j, dict) and "returnValue" in j and isinstance(j["returnValue"], str):
            return json.loads(j["returnValue"])
        return j
    except Exception:
        return r
rpc("initialize", {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "ge137", "version": "1.0"}})
rpc("notifications/initialized", {}, is_notif=True)
for q, free in [("Norway Spruce", False), ("Scots Pine", False), ("European spruce", True), ("pine", True), ("Megascans Trees", True), ("fir tree", True), ("hazel", True), ("shrub", True)]:
    P("=== LISTINGS", q, "freeOnly", free)
    args = {"keywords": q, "count": 16}
    if free:
        args["bFreeOnly"] = True
    r = unwrap(call_fab("SearchFabListings", args))
    if isinstance(r, dict):
        for it in r.get("results", [])[:16]:
            P("  FREE", it.get("free"), "|", it.get("title"), "|", it.get("seller"), "|", it.get("listingId"), "|", ",".join(it.get("assetFormats", [])), "|", it.get("distributionMethod"))
    else:
        P(str(r)[:500])
open(r"D:\SektorC\Scripts\ge137\fab4.txt","w",encoding="utf-8").write("\n".join(OUT))

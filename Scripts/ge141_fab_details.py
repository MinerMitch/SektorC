import urllib.request, json

URL = "http://127.0.0.1:8000/mcp"
sid = None

def rpc(method, params, req_id=1):
    global sid
    headers = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}
    if sid:
        headers["mcp-session-id"] = sid
    req = urllib.request.Request(URL, data=json.dumps({"jsonrpc":"2.0","id":req_id,"method":method,"params":params}).encode("utf-8"), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=60) as resp:
        if "mcp-session-id" in resp.headers:
            sid = resp.headers["mcp-session-id"]
        return json.loads(resp.read().decode("utf-8"))

rpc("initialize", {"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"ge141","version":"1.0"}}, 1)

def call_fab(tool, args, rid):
    r = rpc("tools/call", {"name":"call_tool","arguments":{"toolset_name":"FabToolset.FabToolset","tool_name":tool,"arguments":args}}, rid)
    txt = r.get("result",{}).get("content",[{}])[0].get("text","")
    try:
        j = json.loads(txt)
        if "returnValue" in j:
            return json.loads(j["returnValue"])
        return j
    except Exception:
        return txt

ids = [
    ("Water Materials (tharlevfx)", "063155ea-d9d2-4f29-b09f-33270b0bc861"),
    ("Water Planes (Epic Games)", "d6355850-4bff-41e3-9e65-5403bb0a2e6b"),
    ("Lakeside Water & Sky Kit Lite", "2be1c5f5-c7e0-43ff-8881-c14baf3ae0c2"),
]

for i, (name, lid) in enumerate(ids, start=2):
    print(f"=== DETAILS: {name} ({lid}) ===")
    d = call_fab("GetFabListingDetails", {"listingId": lid}, i)
    print(json.dumps(d, ensure_ascii=False)[:2500])

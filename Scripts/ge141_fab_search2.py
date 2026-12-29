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

print("=== MY LIBRARY (latest 24) ===")
lib = call_fab("SearchFabMyLibrary", {"sortBy": "newest", "count": 24}, 2)
if isinstance(lib, dict):
    for item in lib.get("results", []):
        print(json.dumps({k: item.get(k) for k in ["listingId","title","listingType","seller","fabUrl","canInstall","installable"] if k in item}, ensure_ascii=False))

seen = set()
for idx, (q, lt) in enumerate([
    ("water", ""),
    ("lake water", ""),
    ("river water", ""),
    ("realistic water", ""),
    ("water", "material"),
    ("water", "3d-model"),
], start=3):
    args = {"keywords": q, "assetFormats": "unreal-engine", "bFreeOnly": True, "count": 10}
    if lt:
        args["listingTypes"] = lt
    res = call_fab("SearchFabListings", args, idx)
    print(f"=== SEARCH q={q!r} type={lt!r} ===")
    if isinstance(res, dict):
        items = res.get("results", [])
        for item in items:
            lid = item.get("listingId")
            tag = "[DUP]" if lid in seen else ""
            seen.add(lid)
            print(tag, json.dumps({k: item.get(k) for k in ["listingId","title","listingType","seller","fabUrl","averageRating","ratingCount","inLibrary"] if k in item}, ensure_ascii=False))
    else:
        print(str(res)[:500])

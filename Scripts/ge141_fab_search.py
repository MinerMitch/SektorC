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

print("=== MY LIBRARY: water ===")
lib = call_fab("SearchFabMyLibrary", {"keywords": "water", "count": 20}, 2)
if isinstance(lib, dict):
    for item in lib.get("results", lib.get("items", [])):
        print(json.dumps({k: item.get(k) for k in ["listingId","title","listingType","seller","fabUrl","installable","assetFormats","formats"] if k in item}, ensure_ascii=False))
    if not lib.get("results") and not lib.get("items"):
        print(json.dumps(lib, ensure_ascii=False)[:1500])
else:
    print(str(lib)[:1500])

for idx, q in enumerate(["water", "lake water", "river water", "realistic water", "water shader"], start=3):
    print(f"=== FAB SEARCH (free, unreal-engine): {q} ===")
    res = call_fab("SearchFabListings", {"keywords": q, "assetFormats": "unreal-engine", "maxPrice": 0, "count": 10}, idx)
    if isinstance(res, dict):
        items = res.get("results", res.get("items", []))
        print(f"count={len(items)}")
        for item in items:
            print(json.dumps({k: item.get(k) for k in ["listingId","title","listingType","price","isFree","seller","fabUrl","owned","inLibrary","rating"] if k in item}, ensure_ascii=False))
        if not items:
            print(json.dumps(res, ensure_ascii=False)[:800])
    else:
        print(str(res)[:800])

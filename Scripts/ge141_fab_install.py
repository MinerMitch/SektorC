import urllib.request, json, time, os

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

res = call_fab("SearchFabListings", {"keywords": "water", "assetFormats": "unreal-engine", "bFreeOnly": True, "count": 10}, 2)
targets = {"063155ea-d9d2-4f29-b09f-33270b0bc861", "d6355850-4bff-41e3-9e65-5403bb0a2e6b"}

content_dir = "D:/SektorC/UnrealProject/SektorC/Content"
before_dirs = set(os.listdir(content_dir))
print("BEFORE_CONTENT_DIRS_COUNT:", len(before_dirs), flush=True)

rid = 3
for item in res.get("results", []):
    lid = item.get("listingId")
    if lid in targets:
        opts = item.get("installOptions", [])
        print("FOUND:", lid, item.get("title"), "OPTS:", json.dumps(opts), flush=True)
        if opts:
            opt = opts[0]
            args = {
                "listingId": lid,
                "title": item.get("title"),
                "assetFormat": opt["assetFormat"],
            }
            if "engineVersion" in opt:
                args["engineVersion"] = opt["engineVersion"]
            if "distributionMethod" in opt:
                args["distributionMethod"] = opt["distributionMethod"]
            inst = call_fab("InstallFabListing", args, rid)
            rid += 1
            print("INSTALL_RESULT:", lid, json.dumps(inst, ensure_ascii=False), flush=True)

for sec in range(0, 90, 5):
    time.sleep(5)
    now_dirs = set(os.listdir(content_dir))
    added = sorted(now_dirs - before_dirs)
    # Also check Fab subdir if exists
    fab_sub = os.path.join(content_dir, "Fab")
    fab_items = sorted(os.listdir(fab_sub)) if os.path.isdir(fab_sub) else []
    if added:
        print(f"NEW_DIRS_AT_{sec+5}s:", added, flush=True)
        time.sleep(10)
        for d in added:
            p = os.path.join(content_dir, d)
            cnt = sum(len(files) for _, _, files in os.walk(p))
            print(f"  DIR {d}: {cnt} files", flush=True)
        if len(added) >= 2 or sec >= 30:
            break
    elif sec == 20 or sec == 45 or sec == 85:
        print(f"POLL_{sec+5}s: no top-level new dirs yet; Fab subdirs={len(fab_items)}", flush=True)

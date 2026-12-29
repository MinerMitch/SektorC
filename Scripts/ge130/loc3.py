
import json, math
LAT0, LON0 = 50.843250, 12.913200
ML = 111320.0; MO = 111320.0*math.cos(math.radians(LAT0))
def ll2cm(lat, lon): return ((lon-LON0)*MO*100, -(lat-LAT0)*ML*100)
full = json.load(open(r"D:\SektorC\Generated\GE86_GTA_World\osm_full_chemnitz.json"))
els = full["elements"]
nodes = {e["id"]:(e["lat"], e["lon"]) for e in els if e["type"]=="node"}
ways = [e for e in els if e["type"]=="way"]
salz_nodes=set(); leip_nodes=set(); witt=set()
for w in ways:
    n = w.get("tags",{}).get("name","")
    if n.startswith("Salzstra"): salz_nodes.update(w["nodes"])
    if n.startswith("Leipziger Stra"): leip_nodes.update(w["nodes"])
    if n.startswith("Wittgensdorfer Stra"): witt.add(w["id"])
print("salz-leip common", [(nodes[c], [round(v) for v in ll2cm(*nodes[c])]) for c in salz_nodes & leip_nodes])
for w in ways:
    n = w.get("tags",{}).get("name","")
    if n.startswith("Wittgensdorfer Stra"):
        pts=[nodes[i] for i in w["nodes"] if i in nodes]
        inter=[i for i in w["nodes"] if i in leip_nodes]
        print("witt", w["id"], w["tags"].get("highway"), len(pts), [round(v) for v in ll2cm(*pts[0])], [round(v) for v in ll2cm(*pts[-1])], "inter", [(i,[round(v) for v in ll2cm(*nodes[i])]) for i in inter])

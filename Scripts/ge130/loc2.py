
import json, math
full = json.load(open(r"D:\SektorC\Generated\GE86_GTA_World\osm_full_chemnitz.json"))
els = full["elements"]
nodes = {e["id"]:(e["lat"], e["lon"]) for e in els if e["type"]=="node"}
ways = [e for e in els if e["type"]=="way"]
names = {}
for w in ways:
    n = w.get("tags",{}).get("name")
    if n: names[n]=names.get(n,0)+1
for k in sorted(names):
    if "Leipziger" in k or "Wittgen" in k or "Salz" in k or "Borna" in k:
        print(k, names[k])
leip_nodes=set(); witt_nodes=set()
for w in ways:
    n = w.get("tags",{}).get("name","")
    if n.startswith("Leipziger Stra"): leip_nodes.update(w["nodes"])
    if n.startswith("Wittgensdorfer Stra"): witt_nodes.update(w["nodes"])
common = leip_nodes & witt_nodes
print("common nodes", [(c, nodes.get(c)) for c in common])
osm = json.load(open(r"D:\SektorC\FixPass_GE117\osm_inner_centerline.json"))
salz = osm["salzstrasse"]; leip = osm["leipziger_strasse"]
pts=[tuple(p[:2]) for p in salz]+[tuple(p[:2]) for p in leip[1:]]
cum=[0]
for i in range(1,len(pts)): cum.append(cum[-1]+math.hypot(pts[i][0]-pts[i-1][0], pts[i][1]-pts[i-1][1]))
for i in range(0,len(pts),10):
    print(i, round(cum[i]/100), [round(v) for v in pts[i]])

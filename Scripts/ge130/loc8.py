
import json, math
full = json.load(open(r"D:\SektorC\Generated\GE86_GTA_World\osm_full_chemnitz.json"))
els = full["elements"]
nodes = {e["id"]:(e["lat"], e["lon"]) for e in els if e["type"]=="node"}
ways = [e for e in els if e["type"]=="way"]
LAT0, LON0 = 50.843250, 12.913200
ML = 111320.0; MO = 111320.0*math.cos(math.radians(LAT0))
def ll2cm(lat, lon): return ((lon-LON0)*MO*100, -(lat-LAT0)*ML*100)
# find ways passing near (-156272,-89607) and near (-140000,-82000) and near route
targets={"viewhit":(-156272,-89607), "gridroad":(-140500,-82000), "route1995":(-161642,-86573), "route1827":(-145978,-81076)}
for w in ways:
    t=w.get("tags",{})
    if "highway" not in t: continue
    ps=[ll2cm(*nodes[i]) for i in w["nodes"] if i in nodes]
    for tn, tp in targets.items():
        d=min((math.hypot(p[0]-tp[0], p[1]-tp[1]) for p in ps), default=1e9)
        if d<2500:
            print(tn, w["id"], t.get("highway"), t.get("name"), t.get("lanes"), "d", round(d/100))

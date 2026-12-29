
import json, math
full = json.load(open(r"D:\SektorC\Generated\GE86_GTA_World\osm_full_chemnitz.json"))
els = full["elements"]
nodes = {e["id"]:(e["lat"], e["lon"]) for e in els if e["type"]=="node"}
ways = [e for e in els if e["type"]=="way"]
LAT0, LON0 = 50.843250, 12.913200
ML = 111320.0; MO = 111320.0*math.cos(math.radians(LAT0))
def ll2cm(lat, lon): return ((lon-LON0)*MO*100, -(lat-LAT0)*ML*100)
osm = json.load(open(r"D:\SektorC\FixPass_GE117\osm_inner_centerline.json"))
salz = osm["salzstrasse"]; leip = osm["leipziger_strasse"]
pts=[tuple(p[:2]) for p in salz]+[tuple(p[:2]) for p in leip[1:]]
cum=[0]
for i in range(1,len(pts)): cum.append(cum[-1]+math.hypot(pts[i][0]-pts[i-1][0], pts[i][1]-pts[i-1][1]))
def d2route(p):
    best=1e18; bs=0
    for i in range(len(pts)-1):
        ax,ay=pts[i]; bx,by=pts[i+1]; dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy
        t=0 if L2==0 else max(0,min(1,((p[0]-ax)*dx+(p[1]-ay)*dy)/L2))
        d=math.hypot(p[0]-ax-t*dx,p[1]-ay-t*dy)
        if d<best: best=d; bs=cum[i]+t*(cum[i+1]-cum[i])
    return best, bs
# leipziger ways near junction: print nodes with distance to route
for w in ways:
    n = w.get("tags",{}).get("name","")
    if n.startswith("Leipziger Stra") or n.startswith("Wittgensdorfer Stra"):
        ps=[ll2cm(*nodes[i]) for i in w["nodes"] if i in nodes]
        if not ps: continue
        if min(math.hypot(p[0]+145817, p[1]+81743) for p in ps) > 40000: continue
        ds=[d2route(p) for p in ps]
        print(n[:12], w["id"], w["tags"].get("highway"), "lanes", w["tags"].get("lanes"), "pts", len(ps), "dist2route m", [round(d[0]/100) for d in ds][:12], "s", [round(d[1]/100) for d in ds][:12])

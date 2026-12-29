import unreal, json, math
from collections import Counter
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
def stack(x,y):
    out=[]; z0=60000.0
    for _ in range(10):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-20000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if not h: break
        t=h.to_tuple()
        if not t[0]: break
        a=t[9]
        comp=t[10] if len(t)>10 else None
        mat=""
        try:
            mat = t[10].get_material(0).get_name() if t[10] else ""
        except Exception: pass
        out.append((round(t[4].z,1), (a.get_actor_label() if a else "?"), t[8] if len(t)>8 else -1))
        z0=t[4].z-1.5
    return out
osm = json.load(open(r"D:\SektorC\FixPass_GE117\osm_inner_centerline.json"))
salz = osm["salzstrasse"]; leip = osm["leipziger_strasse"]
pts=[tuple(p[:2]) for p in salz]+[tuple(p[:2]) for p in leip[1:]]
print("npts", len(pts), "keys", list(osm.keys()))
# find index nearest junction (-146500,-86800)
best=min(range(len(pts)), key=lambda i: math.hypot(pts[i][0]+146500, pts[i][1]+86800))
print("junction idx", best, pts[best])
# resample route from idx where route enters leipziger area
start=max(0,best-60)
tops=Counter(); bad=[]
res=[]
for i in range(start, len(pts)-1):
    x0,y0=pts[i]; x1,y1=pts[i+1]
    L=math.hypot(x1-x0,y1-y0)
    n=max(1,int(L/300))
    nx,ny=-(y1-y0)/L,(x1-x0)/L
    for k in range(n):
        t=k/n
        cx,cy=x0+(x1-x0)*t, y0+(y1-y0)*t
        for off in (-500,-250,0,250,500):
            x,y=cx+nx*off, cy+ny*off
            s=stack(x,y)
            if not s: continue
            top=s[0][1]
            tops[top]+=1
            if "Ribbon" not in top:
                bad.append((round(x),round(y),off,s[:3]))
print("tops", tops.most_common(20))
print("bad count", len(bad))
cb=Counter(b[3][0][1] for b in bad)
print("bad tops", cb.most_common(20))
for b in bad[:80]: print(b)
json.dump(bad, open(r"D:\SektorC\Scripts\ge130\scan1_bad.json","w"))


import unreal, json, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
osm = json.load(open(r"D:\SektorC\FixPass_GE117\osm_inner_centerline.json"))
salz = [tuple(p) for p in osm["salzstrasse"]]
leip = [tuple(p) for p in osm["leipziger_strasse"]]
# join: salz ends at junction, leip starts there
pts = [(p[0], p[1]) for p in salz] + [(p[0], p[1]) for p in leip[1:]]
def resample(pts, step):
    res=[pts[0]]
    for i in range(1,len(pts)):
        ax,ay=res[-1]; bx,by=pts[i]
        L=math.hypot(bx-ax,by-ay); n=max(1,int(round(L/step)))
        for k in range(1,n+1):
            t=k/n; res.append((ax+(bx-ax)*t, ay+(by-ay)*t))
    return res
def one(x,y,z0,z1):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,z1), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    if not h: return None
    t=h.to_tuple()
    if not t[0]: return None
    a=t[9]; mat=""
    try:
        c=t[10]
        if c:
            m=c.get_material(0); mat=m.get_name() if m else "None"
    except Exception: pass
    return [round(t[4].z,1), (a.get_actor_label() if a else "?")[:34], mat[:32]]
def stack(x,y):
    out=[]; z0=60000.0
    for _ in range(7):
        h=one(x,y,z0,-20000.0)
        if not h: break
        out.append(h); z0=h[0]-2
    return out
res = resample(pts, 500)
cum=[0.0]
for i in range(1,len(res)):
    cum.append(cum[-1]+math.hypot(res[i][0]-res[i-1][0], res[i][1]-res[i-1][1]))
OFFS = list(range(-3000, 3001, 200))
rows=[]
for i,(x,y) in enumerate(res):
    j0=max(i-1,0); j1=min(i+1,len(res)-1)
    px, py = res[j1][0]-res[j0][0], res[j1][1]-res[j0][1]
    L=math.hypot(px,py) or 1; nx,ny=-py/L, px/L
    prof=[[off, stack(x+nx*off, y+ny*off)[:4]] for off in OFFS]
    rows.append({"s": round(cum[i]/100,1), "x": round(x,1), "y": round(y,1), "yaw": round(math.degrees(math.atan2(py,px)),1), "p": prof})
json.dump(rows, open(r"D:\SektorC\Scripts\ge129\scan_osm.json","w"))
print("done", len(rows), round(cum[-1]/100))


import unreal, json, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
inner = [(p["x"], p["y"], p["z"]) for p in json.load(open(r"D:\SektorC\FixPass_GE117\snapped_inner_route.json"))]
b95 = [tuple(p) for p in json.load(open(r"D:\SektorC\FixPass_GE116\b95_smoothed.json"))["points"]]
a72 = [(p[0]*100, p[1]*100, p[2]*100) for p in json.load(open(r"D:\SektorC\A72_Extended_16km\a72_16km_meta.json"))["centerline_100m"]]
def resample(pts, step):
    res=[pts[0]]
    for i in range(1,len(pts)):
        ax,ay,az=res[-1]; bx,by,bz=pts[i]
        L=math.hypot(bx-ax,by-ay); n=max(1,int(round(L/step)))
        for k in range(1,n+1):
            t=k/n; res.append((ax+(bx-ax)*t, ay+(by-ay)*t, az+(bz-az)*t))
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
def stack(x,y,z):
    out=[]; z0=z+5000
    for _ in range(6):
        h=one(x,y,z0,z-5000)
        if not h: break
        out.append(h); z0=h[0]-2
    return out
OFFS = list(range(-2400, 2401, 200))
result={}
for name, pts, step in [("inner", inner, 500), ("b95", b95, 500), ("a72", a72, 1000)]:
    res=resample(pts, step); cum=[0.0]
    for i in range(1,len(res)):
        cum.append(cum[-1]+math.hypot(res[i][0]-res[i-1][0], res[i][1]-res[i-1][1]))
    rows=[]
    for i,(x,y,z) in enumerate(res):
        j0=max(i-1,0); j1=min(i+1,len(res)-1)
        px, py = res[j1][0]-res[j0][0], res[j1][1]-res[j0][1]
        L=math.hypot(px,py) or 1; nx,ny=-py/L, px/L
        prof=[]
        for off in OFFS:
            st = stack(x+nx*off, y+ny*off, z)
            prof.append([off, st[:3]])
        rows.append({"s": round(cum[i]/100,1), "x": round(x,1), "y": round(y,1), "z": round(z,1), "yaw": round(math.degrees(math.atan2(py,px)),1), "p": prof})
    result[name]=rows
    print(name, len(rows))
json.dump(result, open(r"D:\SektorC\Scripts\ge129\scan_prof.json","w"))
print("done")

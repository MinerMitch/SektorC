
import unreal, json, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
inner = json.load(open(r"D:\SektorC\FixPass_GE117\snapped_inner_route.json"))
pts = [(p["x"], p["y"], p["z"]) for p in inner]
res=[pts[0]]
for i in range(1,len(pts)):
    ax,ay,az=res[-1]; bx,by,bz=pts[i]
    L=math.hypot(bx-ax,by-ay); n=max(1,int(L//500))
    for k in range(1,n+1):
        t=k/n; res.append((ax+(bx-ax)*t, ay+(by-ay)*t, az+(bz-az)*t))
cum=[0.0]
for i in range(1,len(res)):
    cum.append(cum[-1]+math.hypot(res[i][0]-res[i-1][0], res[i][1]-res[i-1][1]))
def one(x,y,z0,z1):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,z1), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    if not h: return None
    t=h.to_tuple()
    if not t[0]: return None
    return (round(t[4].z,1), (t[9].get_actor_label() if t[9] else "?")[:30])
def stack(x,y,z):
    out=[]; z0=z+4000
    for _ in range(6):
        h=one(x,y,z0,z-4000)
        if not h: break
        out.append(h); z0=h[0]-2
    return out
for i,(x,y,z) in enumerate(res):
    sm=cum[i]/100
    if not (1045<=sm<=1190 or 2205<=sm<=2245 or 80<=sm<=130): continue
    px,py=res[min(i+1,len(res)-1)][0]-res[max(i-1,0)][0], res[min(i+1,len(res)-1)][1]-res[max(i-1,0)][1]
    L=math.hypot(px,py) or 1; nx,ny=-py/L, px/L
    row=[]
    for off in (-300,0,300):
        row.append((off, stack(x+nx*off, y+ny*off, z)))
    print(round(sm), round(z), row)

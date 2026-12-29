
import unreal, json, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
print("pie", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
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
def multi(x,y,z):
    hs = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,z+3000), unreal.Vector(x,y,z-3000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out=[]
    for h in hs or []:
        t=h.to_tuple(); out.append((round(t[4].z,1), (t[9].get_actor_label() if t[9] else "?")[:30]))
    return out
for i,(x,y,z) in enumerate(res):
    sm=cum[i]/100
    if not (1040<=sm<=1190 or 2200<=sm<=2245 or 75<=sm<=95): continue
    px,py=res[min(i+1,len(res)-1)][0]-res[max(i-1,0)][0], res[min(i+1,len(res)-1)][1]-res[max(i-1,0)][1]
    L=math.hypot(px,py) or 1; nx,ny=-py/L, px/L
    row=[]
    for off in (-400,-200,0,200,400):
        row.append((off, multi(x+nx*off, y+ny*off, z)[:4]))
    print(round(sm), round(x), round(y), round(z), row)


import unreal, json, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
a72 = [(p[0]*100, p[1]*100, p[2]*100) for p in json.load(open(r"D:\SektorC\A72_Extended_16km\a72_16km_meta.json"))["centerline_100m"]]
def resample(pts, step):
    res=[pts[0]]
    for i in range(1,len(pts)):
        ax,ay,az=res[-1]; bx,by,bz=pts[i]
        L=math.hypot(bx-ax,by-ay); n=max(1,int(round(L/step)))
        for k in range(1,n+1):
            t=k/n; res.append((ax+(bx-ax)*t, ay+(by-ay)*t, az+(bz-az)*t))
    return res
res=resample(a72,1000); cum=[0.0]
for i in range(1,len(res)):
    cum.append(cum[-1]+math.hypot(res[i][0]-res[i-1][0], res[i][1]-res[i-1][1]))
def one(x,y,z0,z1):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,z1), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    if not h: return None
    t=h.to_tuple()
    if not t[0]: return None
    return [round(t[4].z,1), (t[9].get_actor_label() if t[9] else "?")[:26]]
for i,(x,y,z) in enumerate(res):
    s=cum[i]/100
    if not any(abs(s-b)<=16 for b in [1600,3401,5201,9603,11403,13104,14704,15805]): continue
    j0=max(i-1,0); j1=min(i+1,len(res)-1)
    px, py = res[j1][0]-res[j0][0], res[j1][1]-res[j0][1]
    L=math.hypot(px,py) or 1; nx,ny=-py/L, px/L
    row=[]
    for off in (-700,-400,0,400,700):
        xx, yy = x+nx*off, y+ny*off
        st=[]; z0=z+3000
        for _ in range(8):
            h=one(xx,yy,z0,z-3000)
            if not h: break
            st.append(h); z0=h[0]-2
        row.append((off, st))
    print(round(s), row)

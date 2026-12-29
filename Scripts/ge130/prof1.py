
import unreal, json, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
def stack(x,y):
    out=[]; z0=60000.0
    for _ in range(8):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-20000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if not h: break
        t=h.to_tuple()
        if not t[0]: break
        a=t[9]; mat=""
        try:
            c=t[10]
            if c:
                m=c.get_material(0); mat=m.get_name() if m else "None"
        except Exception: pass
        out.append((round(t[4].z,1), (a.get_actor_label() if a else "?")[:22], mat[:26]))
        z0=t[4].z-1.5
    return out
osm = json.load(open(r"D:\SektorC\FixPass_GE117\osm_inner_centerline.json"))
salz = osm["salzstrasse"]; leip = osm["leipziger_strasse"]
pts=[tuple(p[:2]) for p in salz]+[tuple(p[:2]) for p in leip[1:]]
cum=[0]
for i in range(1,len(pts)): cum.append(cum[-1]+math.hypot(pts[i][0]-pts[i-1][0], pts[i][1]-pts[i-1][1]))
def at(s):
    s*=100
    for i in range(len(pts)-1):
        if cum[i] <= s <= cum[i+1]:
            t=(s-cum[i])/(cum[i+1]-cum[i] or 1)
            x=pts[i][0]+t*(pts[i+1][0]-pts[i][0]); y=pts[i][1]+t*(pts[i+1][1]-pts[i][1])
            dx=pts[i+1][0]-pts[i][0]; dy=pts[i+1][1]-pts[i][1]; L=math.hypot(dx,dy)
            return x,y,-dy/L,dx/L
for s in range(1300, 2600, 50):
    x,y,nx,ny = at(s)
    prof=""
    zs=[]
    for off in range(-2400, 2401, 300):
        st=stack(x+nx*off, y+ny*off)
        labs=[q[1] for q in st]
        road=[l for l in labs if l.startswith(("CRO","GE118","SM_Str","SM_NWO"))]
        if labs and labs[0].startswith("SM_Geb"): c="B"
        elif road and labs[0].startswith("SM_Gel"): c="g"
        elif labs and labs[0].startswith("GE118"): c="R"
        elif labs and labs[0].startswith("CRO"): c="C"
        elif road: c="s"
        else: c="."
        prof+=c
        if off==0 and st: zs=st[:3]
    print(s, round(x), round(y), prof, zs)

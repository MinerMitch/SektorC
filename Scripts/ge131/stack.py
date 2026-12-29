import unreal, json
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
def stack(x,y):
    out=[]; z0=60000.0
    for _ in range(8):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-20000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if not h: break
        t=h.to_tuple()
        if not t[0]: break
        a=t[9]; c=t[10] if len(t)>10 else None
        mat=None
        try:
            mat = c.get_material(0).get_name() if c and c.get_material(0) else None
        except Exception: pass
        out.append((round(t[4].z,1), (a.get_actor_label() if a else "?"), (c.get_name() if c else None), mat))
        z0=t[4].z-1.5
    return out
line=json.load(open("D:/SektorC/Scripts/ge130/ribbon_line.json"))
import math
pts=[]
for i in range(len(line)-1):
    a=line[i]; b=line[i+1]
    d=math.hypot(b[0]-a[0], b[1]-a[1]); n=max(1,int(d/2500))
    for k in range(n):
        t=k/n; pts.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t, math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))))
for i in [3,4,5,6,7,8,9,10,11]:
    x,y,z,yaw=pts[i]
    rx=math.cos(math.radians(yaw+90)); ry=math.sin(math.radians(yaw+90))
    for off in (-500,-250,0,250,500):
        print(i, off, stack(x+rx*off, y+ry*off)[:4])

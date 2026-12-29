
import unreal, json, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def stack(x,y,ztop=20000):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,ztop), unreal.Vector(x,y,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out=[]
    for h in hits or []:
        t=h.to_tuple()
        comp=t[10]; actor=t[9]
        m=comp.get_material(0)
        out.append((round(t[5].z,1), actor.get_actor_label() if actor else None, m.get_name() if m else None))
    return out[:4]
C=json.load(open("D:/SektorC/Scripts/ge129/route_center.json"))
rows=[]
for i,p in enumerate(C):
    a=C[max(i-1,0)]; b=C[min(i+1,len(C)-1)]
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy) or 1
    rx,ry=-dy/L,dx/L
    prof=[]
    for off in range(-1400,1401,100):
        prof.append((off, stack(p[0]+rx*off, p[1]+ry*off)))
    rows.append(dict(i=i,x=p[0],y=p[1],prof=prof))
# A72
A=json.load(open("D:/SektorC/Scripts/ge129/a72_st.json"))
ar=[]
for st in A:
    yaw=math.radians(st["yaw"])
    fx,fy=math.cos(yaw),math.sin(yaw)
    rx,ry=-fy,fx
    prof=[]
    for off in range(-2000,2001,100):
        prof.append((off, stack(st["x"]+rx*off, st["y"]+ry*off)))
    ar.append(dict(s=st["s"],x=st["x"],y=st["y"],yaw=st["yaw"],prof=prof))
json.dump(dict(route=rows,a72=ar), open("D:/SektorC/Scripts/ge129/laneprof.json","w"))
print(len(rows),len(ar))

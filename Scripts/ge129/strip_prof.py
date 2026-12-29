
import unreal, json
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
S = json.load(open("D:/SektorC/Scripts/ge129/strips.json"))
def trace(x,y,z):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,z+3000), unreal.Vector(x,y,z-3000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out=[]
    for h in hits or []:
        t=h.to_tuple()
        comp=t[10]; actor=t[9]
        mat=None
        try:
            m=comp.get_material(0); mat=m.get_name() if m else None
        except Exception: pass
        out.append((round(t[5].z,1), actor.get_actor_label() if actor else None, mat))
    return out
res={}
for k,v in S.items():
    C=v['C']; rows=[]
    for i in range(1,len(C)-1,2):
        x,y,z=C[i]
        px,py_,pz=C[i-1]; nx,ny,nz=C[i+1]
        dx,dy=nx-px,ny-py; L=(dx*dx+dy*dy)**0.5 or 1
        rx,ry=dy/L,-dx/L  # right of direction
        prof=[]
        for off in range(-1600,1601,200):
            prof.append((off, trace(x+rx*off, y+ry*off, z)[:3]))
        rows.append(dict(i=i,x=x,y=y,z=z,prof=prof))
    res[k]=rows
    print(k,len(rows))
json.dump(res, open("D:/SektorC/Scripts/ge129/strip_prof.json","w"))


import unreal, math
exec(open("D:/SektorC/Scripts/ge131/ismscan.py").read().split("res={}")[0])
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); w=ues.get_editor_world()
# topmost hit per point, classify
from collections import defaultdict
top=defaultdict(list)
for x in range(-173500,-165000,50):
    for y in range(-99500,-95500,50):
        h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,20000), unreal.Vector(x,y,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if h is None: continue
        t=h.to_tuple()
        if not t[0]: continue
        a=t[9]; c=t[10]
        key=(a.get_actor_label() if a else "?", c.static_mesh.get_name() if isinstance(c,unreal.StaticMeshComponent) and c.static_mesh else (c.get_class().get_name() if c else "?"))
        top[key].append((x,y,round(t[4].z)))
for k,v in top.items():
    xs=[p[0] for p in v]; ys=[p[1] for p in v]; zs=[p[2] for p in v]
    print("TOP", k, len(v), "x", min(xs), max(xs), "y", min(ys), max(ys), "z", min(zs), max(zs))
# for bridge top points, is it on asphalt ribbon and how high above road
for k in top:
    if 'Bruecke' in k[0]:
        on=[p for p in top[k] if any(q[1]==0 for q in rib(p[0],p[1]))]
        print("  onAsphalt", k, len(on), "dz", sorted(set(p[2]-round(max(q[0] for q in rib(p[0],p[1]))) for p in on))[:20])
        print("  sample", on[:12])


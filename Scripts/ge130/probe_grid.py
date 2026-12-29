import unreal, json
from collections import Counter
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def trace(x,y, complex_=True):
    out=[]; z0=60000.0
    for _ in range(8):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-20000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, complex_, [], unreal.DrawDebugTrace.NONE, True)
        if not h: break
        t=h.to_tuple()
        if not t[0]: break
        a=t[9]; comp=t[10] if len(t)>10 else None
        mat=None
        try:
            mat = comp.get_material_from_collision_face_index(t[8])[0] if hasattr(comp,'get_material_from_collision_face_index') else None
        except Exception as e:
            mat=None
        out.append((round(t[4].z,1), a.get_actor_label() if a else "?", comp.get_name() if comp else "?", mat.get_name() if mat else None, t[8] if len(t)>8 else -1))
        z0=t[4].z-1.5
    return out
# grid around viewport road area and junction
res=[]
cnt=Counter()
for x in range(-172000, -140000, 150):
    for y in range(-98000, -82000, 150):
        s=trace(x,y)
        if not s: continue
        cnt[s[0][1]]+=1
        res.append((x,y,s[:4]))
print(cnt.most_common(40))
json.dump(res, open("D:/SektorC/Scripts/ge130/probe_grid.json","w"))
# sample a few points
for (x,y) in [(-161000,-92000),(-160000,-91000)]:
    print(x,y,trace(x,y))

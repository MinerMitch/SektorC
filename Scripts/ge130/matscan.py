import unreal, json
from collections import Counter
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
rib=acts["GE118_LeipzigerStr_Asphalt_Ribbon"].get_component_by_class(unreal.StaticMeshComponent)
def stack(x,y):
    out=[]; z0=60000.0
    ign=[]
    for _ in range(6):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-20000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if not h: break
        t=h.to_tuple()
        if not t[0]: break
        a=t[9]; comp=t[10]
        mat=None
        try:
            r=comp.get_material_from_collision_face_index(t[8])
            mm = r[0] if isinstance(r,tuple) else r
            mat = mm.get_name() if mm else None
        except Exception as e:
            mat="ERR"
        out.append((round(t[4].z,1), a.get_actor_label() if a else "?", mat, t[8]))
        z0=t[4].z-1.5
    return out
cnt=Counter(); odd=[]
res=[]
for x in range(-170000, -140000, 40):
    for y in range(-96000, -82000, 40):
        s=stack(x,y)
        if not s: continue
        cnt[(s[0][1], s[0][2])]+=1
        res.append((x,y,s[:3]))
for k,v in cnt.most_common(40): print(k,v)
json.dump(res, open("D:/SektorC/Scripts/ge130/matscan.json","w"))


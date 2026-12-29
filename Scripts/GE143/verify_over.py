import unreal, math
from collections import defaultdict
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ignore = []
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab.startswith("HISM_GTA_Bruecken") or "WaterVolume" in lab or "Wasser" in lab:
        ignore.append(a)

def ground(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x,y,3000), unreal.Vector(x,y,-800), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore, unreal.DrawDebugTrace.NONE, True)
    if not hits: return None, None
    for h in hits:
        d = h.to_dict()
        actor = d.get("hit_actor")
        lab = actor.get_actor_label() if actor else ""
        if any(k in lab for k in ("Baum","Gras","Bush","Busch")): continue
        return lab, d["impact_point"].z
    return None, None

sm = unreal.load_asset("/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143")
orig = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
md = sm.get_static_mesh_description(0)
mo = orig.get_static_mesh_description(0)

# compare vertices by id
over = []
n = 0
for i in range(md.get_vertex_count()):
    v = unreal.VertexID(i)
    if not md.is_vertex_valid(v): continue
    p = md.get_vertex_position(v)
    o = mo.get_vertex_position(v)
    if abs(p.z - o.z) < 0.01 and abs(p.x-o.x)<0.01:
        continue
    n += 1
    lab, gz = ground(p.x, p.y)
    if gz is not None and gz > 180 and p.z > gz + 2:
        over.append((round(p.x), round(p.y), round(o.z,1), round(p.z,1), round(gz,1), lab))
print("moved", n, "above ground", len(over))
for e in sorted(over, key=lambda t: -(t[3]-t[4]))[:25]:
    print(e)

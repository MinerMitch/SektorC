import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
cars = {}
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ("BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37"):
        cars[a.get_actor_label()] = a
ign = list(cars.values())
def trace(x, y, ignore, z0=4000, z1=-2000):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x, y, z0), unreal.Vector(x, y, z1), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore, unreal.DrawDebugTrace.NONE, True)
    out = []
    for h in hits or []:
        t = h.to_tuple()
        act = t[9]
        comp = t[10]
        mesh = ""
        if comp and isinstance(comp, unreal.StaticMeshComponent) and comp.static_mesh: mesh = comp.static_mesh.get_name()
        if comp and isinstance(comp, unreal.InstancedStaticMeshComponent) and comp.static_mesh: mesh = "ISM:" + comp.static_mesh.get_name()
        out.append((round(t[4].z, 1), act.get_actor_label() if act else None, comp.get_name() if comp else None, mesh))
    return out
import math
for lab, a in cars.items():
    l = a.get_actor_location(); yaw = math.radians(a.get_actor_rotation().yaw)
    print("=====", lab, l)
    for dx in (-200, -100, 0, 100, 200):
        for dy in (-100, 0, 100):
            x = l.x + dx*math.cos(yaw) - dy*math.sin(yaw)
            y = l.y + dx*math.sin(yaw) + dy*math.cos(yaw)
            print("  ", dx, dy, trace(x, y, ign)[:4])
# neighbors
for a in eas.get_all_level_actors():
    l = a.get_actor_location()
    o, e = a.get_actor_bounds(False)
    for lab, c in cars.items():
        cl = c.get_actor_location()
        if abs(o.x - cl.x) < e.x + 350 and abs(o.y - cl.y) < e.y + 350 and abs(o.z - cl.z) < e.z + 300 and a != c:
            print("near", lab, ":", a.get_actor_label(), a.get_class().get_name(), "org", round(o.x), round(o.y), round(o.z), "ext", round(e.x), round(e.y), round(e.z))

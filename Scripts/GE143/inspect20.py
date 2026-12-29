import unreal, math
from collections import defaultdict
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()

for a in eas.get_all_level_actors():
    if a.get_actor_label() != "HISM_GTA_Bruecken_Fussgaenger":
        continue
    c = a.get_components_by_class(unreal.InstancedStaticMeshComponent)[0]
    t = c.get_instance_transform(13, True)
    bm = c.get_editor_property("static_mesh")
    md = bm.get_static_mesh_description(0)
    # group materials
    print("groups", md.get_polygon_group_count())
    pts = []
    for i in range(md.get_vertex_count()):
        v = unreal.VertexID(i)
        if not md.is_vertex_valid(v): continue
        p = md.get_vertex_position(v)
        wp = t.transform_location(p)
        pts.append((p.x, p.y, p.z, wp.x, wp.y, wp.z))
    # local y distribution
    ys = sorted(set(round(p[1],1) for p in pts))
    print("local y unique sample", ys[:30], "count", len(ys))
    xs = sorted(set(round(p[0],1) for p in pts))
    print("local x unique", xs[:40], "count", len(xs))

# path material near bridge ends: sample triangles? Use line trace and component material via face?
# Check gravel by tracing and reading material
def trace_mat(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x,y,3000), unreal.Vector(x,y,-500), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out = []
    if not hits: return out
    for h in hits:
        d = h.to_dict()
        actor = d.get("hit_actor")
        lab = actor.get_actor_label() if actor else "?"
        if any(k in lab for k in ("Baum","Gras","Bush")): continue
        mat = None
        comp = d.get("hit_component")
        face = d.get("face_index")
        try:
            if comp and face is not None and face >= 0 and hasattr(comp, "get_material_from_collision_face_index"):
                m, sec = comp.get_material_from_collision_face_index(face)
                mat = m.get_name() if m else None
        except Exception as e:
            mat = "err"
        out.append((lab, round(d["impact_point"].z,1), mat, face))
    return out

yaw = math.radians(75.37)
ax = (math.cos(yaw), math.sin(yaw))
px = (-math.sin(yaw), math.cos(yaw))
print("=== materials along bridge axis ===")
for s in range(-800, 801, 50):
    x = 27858 + ax[0]*s
    y = -3227 + ax[1]*s
    print(s, trace_mat(x, y)[:3])

print("=== materials offset along river +180 ===")
for s in range(-700, 701, 100):
    x = 27858 + ax[0]*s + px[0]*180
    y = -3227 + ax[1]*s + px[1]*180
    print("P", s, trace_mat(x, y)[:3])
print("=== materials offset along river -180 ===")
for s in range(-700, 701, 100):
    x = 27858 + ax[0]*s - px[0]*180
    y = -3227 + ax[1]*s - px[1]*180
    print("M", s, trace_mat(x, y)[:3])

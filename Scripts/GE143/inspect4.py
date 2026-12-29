import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cx, cy = 27858.0, -3227.0

def overlaps(a, r=6000):
    try:
        o, e = a.get_actor_bounds(False)
    except Exception:
        return False, None, None
    if o.x - e.x - r < cx < o.x + e.x + r and o.y - e.y - r < cy < o.y + e.y + r:
        return True, o, e
    return False, o, e

for a in eas.get_all_level_actors():
    ok, o, e = overlaps(a)
    if not ok:
        continue
    label = a.get_actor_label()
    if any(k in label for k in ('Baum','Gras','Grass','Bush','Laterne','HISM_SM_')):
        # still print if bounds are small
        pass
    mats = []
    try:
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                mats.append(m.get_name() if m else "None")
    except Exception as ex:
        mats.append(str(ex))
    print("B", label, a.get_class().get_name(), "origin", round(o.x), round(o.y), round(o.z), "ext", round(e.x), round(e.y), round(e.z), "mats", ",".join(mats[:12]))

# water mesh sections
sm = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
print("WATER", sm)
print("num lods", sm.get_num_lods() if sm else None)
try:
    print("sections", unreal.EditorStaticMeshLibrary.get_number_verts(sm, 0))
except Exception as e:
    print("verts err", e)

# mesh description
try:
    md = sm.get_static_mesh_description(0)
    print("MD", md)
    print("verts", md.get_vertex_count(), "polys", md.get_polygon_count(), "groups", md.get_polygon_group_count())
except Exception as e:
    print("md err", e)

# pedestrian bridge mesh bounds
for p in ["/Game/SektorC/Props/GTA_World/Bridges/SM_Chemnitz_Bruecke_Fussgaenger", "/Game/SektorC/Props/GTA_World/Bridges/SM_Chemnitz_Bruecke_Stein"]:
    m = unreal.load_asset(p)
    b = m.get_bounding_box()
    print("MESH", p, "min", b.min, "max", b.max)
    try:
        bs = m.get_editor_property('body_setup')
        print("  collision", bs.get_editor_property('collision_trace_flag') if bs else None)
    except Exception as e:
        print("  col err", e)

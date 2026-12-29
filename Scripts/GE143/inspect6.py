import unreal, math, collections
sm = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
md = sm.get_static_mesh_description(0)
sms = sm.get_editor_property("static_materials")
for i, s in enumerate(sms):
    print("SLOT", i, s.get_editor_property("material_slot_name"), s.get_editor_property("material_interface").get_name() if s.get_editor_property("material_interface") else None)

for gi in range(2):
    pg = unreal.PolygonGroupID(gi)
    try:
        print("PG slot name", gi, md.get_polygon_group_material_slot_name(pg) if hasattr(md, "get_polygon_group_material_slot_name") else "no")
    except Exception as e:
        print("slotname err", e)
    polys = md.get_polygon_group_polygons(pg)
    zs = []
    xs = []
    ys = []
    verts = set()
    for p in polys:
        for v in md.get_polygon_vertices(p):
            vid = v.id_value if hasattr(v, "id_value") else int(v)
            if vid in verts:
                continue
            verts.add(vid)
            pos = md.get_vertex_position(v)
            xs.append(pos.x); ys.append(pos.y); zs.append(pos.z)
    zs_sorted = sorted(zs)
    def pct(a, q):
        return a[int((len(a)-1)*q)]
    print("GROUP", gi, "nverts", len(verts), "x", round(min(xs)), round(max(xs)), "y", round(min(ys)), round(max(ys)), "z", round(min(zs),1), round(max(zs),1), "zmed", round(pct(zs_sorted,0.5),1), "z10", round(pct(zs_sorted,0.1),1), "z90", round(pct(zs_sorted,0.9),1))
    # histogram of z rounded to 10
    hist = collections.Counter(int(round(z/10.0)*10) for z in zs)
    print("  zhist", sorted(hist.items())[:40], "..." if len(hist)>40 else "")

# actor transform of water
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "SM_Karte_v5_Wasser":
        print("ACTOR", a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d())
        c = a.static_mesh_component
        print("collision", c.get_collision_enabled(), c.get_collision_profile_name())
        print("mats", [c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())])
        print("mesh", c.static_mesh.get_path_name())

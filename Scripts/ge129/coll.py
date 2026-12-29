import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
print("pie", les.is_in_play_in_editor())
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ("BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37"):
        print("=====", a.get_actor_label(), a.get_actor_location(), a.get_actor_rotation())
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh and "Matinee" not in c.static_mesh.get_name():
                sm = c.static_mesh
                b = sm.get_bounds()
                print("  ", c.get_name(), sm.get_name(), "coll", c.get_collision_enabled(), c.get_collision_profile_name(), "rel", c.get_editor_property("relative_location"), c.get_editor_property("relative_rotation"), "scale", c.get_editor_property("relative_scale3d"), "meshbounds org", b.origin, "ext", b.box_extent, "attach", c.get_attach_parent().get_name() if c.get_attach_parent() else None, "attachSocket", c.get_attach_socket_name())
                bs = sm.get_editor_property("body_setup")
                if bs:
                    ag = bs.get_editor_property("agg_geom")
                    print("      agg sph", len(ag.get_editor_property("sphere_elems")), "box", len(ag.get_editor_property("box_elems")), "sphyl", len(ag.get_editor_property("sphyl_elems")), "convex", len(ag.get_editor_property("convex_elems")), "trace", bs.get_editor_property("collision_trace_flag"))
                    for bx in ag.get_editor_property("box_elems"):
                        print("      box", bx.get_editor_property("center"), bx.get_editor_property("x"), bx.get_editor_property("y"), bx.get_editor_property("z"))
                    for cv in ag.get_editor_property("convex_elems"):
                        try:
                            print("      convex verts", len(cv.get_editor_property("vertex_data")))
                        except Exception as e: print("convex", e)
        m = a.get_component_by_class(unreal.SkeletalMeshComponent)
        sk = m.get_skeletal_mesh_asset()
        pa = sk.get_editor_property("physics_asset")
        print("   skm", sk.get_name(), "physasset", pa.get_name() if pa else None)
        b = sk.get_bounds(); print("   skm bounds", b.origin, b.box_extent)
        if pa:
            for sb in pa.get_editor_property("skeletal_body_setups"):
                ag = sb.get_editor_property("agg_geom")
                info = []
                for sp in ag.get_editor_property("sphyl_elems"):
                    info.append(("sphyl", sp.get_editor_property("center"), sp.get_editor_property("radius"), sp.get_editor_property("length")))
                for sp in ag.get_editor_property("sphere_elems"):
                    info.append(("sph", sp.get_editor_property("center"), sp.get_editor_property("radius")))
                for bx in ag.get_editor_property("box_elems"):
                    info.append(("box", bx.get_editor_property("center"), bx.get_editor_property("x"), bx.get_editor_property("y"), bx.get_editor_property("z")))
                print("     body", sb.get_editor_property("bone_name"), info, "convex", len(ag.get_editor_property("convex_elems")))

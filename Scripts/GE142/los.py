import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
cm = pc.player_camera_manager
cl = cm.get_camera_location()
print("CAM", cl, cm.get_camera_rotation())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    lab = a.get_actor_label()
    if lab in ("BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37","SM_Salz_GE111_Car_13") or lab.startswith("SM_Salz_GE111_Car"):
        l = a.get_actor_location()
        o, e = a.get_actor_bounds(False)
        print("OBJ", lab, a.get_class().get_name(), "(%.0f, %.0f, %.0f)" % (l.x,l.y,l.z), "hidden", a.get_editor_property("hidden"), "bounds ext", (round(e.x), round(e.y), round(e.z)))
        res = unreal.SystemLibrary.line_trace_multi(w, cl, unreal.Vector(l.x, l.y, l.z+80), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [pc.get_controlled_pawn()], unreal.DrawDebugTrace.NONE, True)
        hits=[]
        for h in res or []:
            t = h.to_tuple()
            if t[0]:
                hits.append(t[9].get_actor_label() if t[9] else "?")
        print("   blockers", hits[:8])
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            print("   comp", c.get_name(), "vis", c.is_visible(), "mesh", (c.get_editor_property("static_mesh").get_name() if isinstance(c, unreal.StaticMeshComponent) and c.get_editor_property("static_mesh") else ""), (c.get_editor_property("skeletal_mesh_asset").get_name() if isinstance(c, unreal.SkeletalMeshComponent) and c.get_editor_property("skeletal_mesh_asset") else ""))

import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
cm = pc.player_camera_manager
cl = cm.get_camera_location()
rot = cm.get_camera_rotation()
print("CAM", cl, rot, "vt", pc.get_view_target().get_actor_label())
f = unreal.MathLibrary.get_forward_vector(rot)
for dz in (0, 80, 160, -40):
    end = unreal.Vector(cl.x + f.x*2500, cl.y + f.y*2500, cl.z + f.z*2500 + dz)
    res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(cl.x, cl.y, cl.z+dz), end, unreal.TraceTypeQuery.ECC_VISIBILITY, True, [pc.get_view_target()], unreal.DrawDebugTrace.NONE, True)
    hits=[]
    for h in res or []:
        t = h.to_tuple()
        if t[0]:
            comp = t[10].get_name() if t[10] else ""
            hits.append("%s/%s" % (t[9].get_actor_label() if t[9] else "?", comp))
    print("dz", dz, hits[:6])

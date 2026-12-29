import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
cm = pc.player_camera_manager
cl = cm.get_camera_location()
print("CAM", cl, cm.get_camera_rotation(), "viewtarget", pc.get_view_target().get_actor_label())
res = unreal.SystemLibrary.line_trace_multi(w, cl, unreal.Vector(cl.x, cl.y, cl.z+3000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
for h in res or []:
    t = h.to_tuple()
    if t[0]:
        print("above", t[9].get_actor_label() if t[9] else "?", "z %.0f" % t[4].z)
# forward-up
rot = cm.get_camera_rotation()
f = unreal.MathLibrary.get_forward_vector(rot)
end = unreal.Vector(cl.x + f.x*3000, cl.y + f.y*3000, cl.z + f.z*3000 + 800)
res = unreal.SystemLibrary.line_trace_multi(w, cl, end, unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
for h in res or []:
    t = h.to_tuple()
    if t[0]:
        print("fwd", t[9].get_actor_label() if t[9] else "?", t[10].get_name() if t[10] else "", "at (%.0f, %.0f, %.0f)" % (t[4].x, t[4].y, t[4].z))

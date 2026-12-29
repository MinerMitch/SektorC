import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
car = pc.get_controlled_pawn()
cl = car.get_actor_location()
fwd = car.get_actor_forward_vector()
for dist in (-1200,-800,-400,0,400,800):
    s = unreal.Vector(cl.x + fwd.x*dist, cl.y + fwd.y*dist, cl.z + 300)
    e = unreal.Vector(s.x, s.y, cl.z - 500)
    res = unreal.SystemLibrary.line_trace_multi(w, s, e, unreal.TraceTypeQuery.ECC_VISIBILITY, True, [car], unreal.DrawDebugTrace.NONE, True)
    hits=[]
    for h in res or []:
        t = h.to_tuple()
        if t[0]:
            hits.append("%s z=%.0f" % (t[9].get_actor_label() if t[9] else "?", t[4].z))
    print("along %dcm:" % dist, hits[:3])

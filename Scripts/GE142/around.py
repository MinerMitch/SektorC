import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
for car in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    cl = car.get_actor_location()
    print("=====", car.get_actor_label(), "(%.0f, %.0f, %.0f)" % (cl.x, cl.y, cl.z), "yaw %.1f" % car.get_actor_rotation().yaw)
    rows=[]
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if a == car: continue
        l = a.get_actor_location()
        d = math.hypot(l.x-cl.x, l.y-cl.y)
        if d < 1200:
            rows.append((d, a.get_actor_label(), a.get_class().get_name(), l.z))
    for r in sorted(rows)[:25]:
        print("   %.1fm %s | %s | z %.0f" % (r[0]/100, r[1], r[2], r[3]))
    fwd = car.get_actor_forward_vector()
    for dist in (300, 600, 1000, 1500):
        s = unreal.Vector(cl.x + fwd.x*dist, cl.y + fwd.y*dist, cl.z + 120)
        e = unreal.Vector(s.x, s.y, cl.z - 400)
        res = unreal.SystemLibrary.line_trace_multi(w, s, e, unreal.TraceTypeQuery.ECC_VISIBILITY, True, [car], unreal.DrawDebugTrace.NONE, True)
        hits=[]
        for h in res or []:
            t = h.to_tuple()
            if t[0]:
                hits.append("%s z=%.0f" % (t[9].get_actor_label() if t[9] else "?", t[4].z))
        print("   ahead %dcm ground:" % dist, hits[:3])

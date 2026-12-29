import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
print("PLAYER", pawn.get_actor_label(), pawn.get_actor_location(), "yaw", pawn.get_actor_rotation().yaw, "ctrl", pc.get_control_rotation())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    loc = a.get_actor_location(); rot = a.get_actor_rotation()
    mesh = a.get_component_by_class(unreal.SkeletalMeshComponent)
    vel = mesh.get_physics_linear_velocity()
    print("%s (%.1f,%.1f,%.1f) p%.1f y%.1f r%.1f vel=(%.1f,%.1f,%.1f)" % (a.get_actor_label(), loc.x, loc.y, loc.z, rot.pitch, rot.yaw, rot.roll, vel.x, vel.y, vel.z))
    # ground under
    res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(loc.x, loc.y, loc.z+80), unreal.Vector(loc.x, loc.y, loc.z-400), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [a], unreal.DrawDebugTrace.NONE, True)
    for h in res or []:
        t = h.to_tuple()
        if t[0]:
            print("   ground", t[9].get_actor_label() if t[9] else "?", round(t[4].z,1), "dz", round(loc.z-t[4].z,1))
            break
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if "DayNight" in a.get_class().get_name():
        a.set_time_of_day(13.5)
        print("TIME", a.get_formatted_time_string())

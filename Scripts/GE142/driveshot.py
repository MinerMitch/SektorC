import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(w, "ShowFlag.Splines 0")
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
mesh = pawn.get_component_by_class(unreal.SkeletalMeshComponent)
vel = mesh.get_physics_linear_velocity() if mesh else pawn.get_velocity()
kmh = vel.length() * 0.036
l = pawn.get_actor_location(); r = pawn.get_actor_rotation()
print("controlled", pawn.get_actor_label(), "(%.1f, %.1f, %.1f)" % (l.x,l.y,l.z), "kmh %.1f" % kmh, "rot p=%.1f y=%.1f r=%.1f" % (r.pitch, r.yaw, r.roll))
res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(l.x, l.y, l.z+150), unreal.Vector(l.x, l.y, l.z-500), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [pawn], unreal.DrawDebugTrace.NONE, True)
for h in res or []:
    t = h.to_tuple()
    if t[0]:
        print("ground", t[9].get_actor_label() if t[9] else "?", "z %.1f" % t[4].z)
        break
traff = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if "TrafficVehicle" in a.get_class().get_name()]
print("TRAFFIC_VEHICLES_PIE", len(traff))
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE142/shots/02_fahrer_sportscar_salzstrasse.png")
print("SHOT")

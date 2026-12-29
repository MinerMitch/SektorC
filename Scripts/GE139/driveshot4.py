import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
mesh = pawn.get_component_by_class(unreal.SkeletalMeshComponent)
vel = mesh.get_physics_linear_velocity() if mesh else pawn.get_velocity()
kmh = (vel.x**2+vel.y**2+vel.z**2)**0.5 * 0.036
loc = pawn.get_actor_location()
print("controlled", pawn.get_actor_label(), "(%.1f,%.1f,%.1f)" % (loc.x, loc.y, loc.z), "kmh", round(kmh,1), "rot", pawn.get_actor_rotation())
mv = pawn.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
if mv:
    print("throttle", mv.get_throttle_input())
res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(loc.x, loc.y, loc.z+80), unreal.Vector(loc.x, loc.y, loc.z-400), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [pawn], unreal.DrawDebugTrace.NONE, True)
for h in res or []:
    t = h.to_tuple()
    if t[0]:
        print("ground", t[9].get_actor_label() if t[9] else "?", round(t[4].z,1))
        break
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE139/shots/04_fahrer_offroader_sachsenring.png")
print("shot")

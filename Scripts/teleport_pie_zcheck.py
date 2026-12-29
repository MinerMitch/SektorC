import unreal

gw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(gw, 0)
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
loc = pawn.get_actor_location()
vel = pawn.get_velocity()

# ground under the vehicle
start = unreal.Vector(loc.x, loc.y, loc.z + 400.0)
end = unreal.Vector(loc.x, loc.y, loc.z - 800.0)
hit = unreal.SystemLibrary.line_trace_single(
    gw, start, end, unreal.TraceTypeQuery.ECC_VISIBILITY, True, [pawn], unreal.DrawDebugTrace.NONE, True)
ground = None
label = None
if hit:
    t = hit.to_tuple()
    if t[0]:
        ground = t[4].z
        label = t[9].get_actor_label() if t[9] else "?"

print("PAWN", pawn.get_class().get_name())
print("LOC %.2f %.2f %.2f" % (loc.x, loc.y, loc.z))
print("YAW %.2f VEL %.2f VZ %.2f" % (pawn.get_actor_rotation().yaw, vel.length(), vel.z))
print("DRIVING", pc.is_driving_vehicle(), "MENU", pc.is_teleport_menu_open())
print("GROUND", label, ground)
if ground is not None:
    print("CLEARANCE %.2f" % (loc.z - ground))

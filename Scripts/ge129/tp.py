import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
gw = ues.get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
pc = unreal.GameplayStatics.get_player_controller(gw, 0)
print("pawn", pawn.get_actor_location(), pc.get_player_view_point())
def look(src, dst):
    dx, dy, dz = dst.x-src.x, dst.y-src.y, dst.z-src.z
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
loc = unreal.Vector(-18600.0, -4700.0, 2900.0)
pawn.set_actor_location(loc, False, True)
pc.set_control_rotation(look(loc, unreal.Vector(-19500.0, -3150.0, 2180.0)))

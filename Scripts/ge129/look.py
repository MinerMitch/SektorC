import unreal, math
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
gw = ues.get_game_world()
pc = unreal.GameplayStatics.get_player_controller(gw, 0)
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
print("pawn", pawn.get_actor_location())
def look(src, dst):
    dx, dy, dz = dst.x-src.x, dst.y-src.y, dst.z-src.z
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
src = pawn.get_actor_location() + unreal.Vector(0, 0, 60)
pc.set_control_rotation(look(src, unreal.Vector(-19500.0, -3150.0, 2150.0)))
print("rot", pc.get_control_rotation())

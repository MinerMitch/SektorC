import sys
import unreal

index = int(sys.argv[1]) if len(sys.argv) > 1 else 0
gw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(gw, 0)
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
before = pawn.get_actor_location()
print("BEFORE %.2f %.2f %.2f" % (before.x, before.y, before.z))
pc.teleport_to_index(index)
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
after = pawn.get_actor_location()
vel = pawn.get_velocity()
print("AFTER idx=%d %s %.2f %.2f %.2f yaw=%.1f vel=%.2f driving=%s menu=%s" % (
    index, pawn.get_class().get_name(), after.x, after.y, after.z,
    pawn.get_actor_rotation().yaw, vel.length(), pc.is_driving_vehicle(), pc.is_teleport_menu_open()))

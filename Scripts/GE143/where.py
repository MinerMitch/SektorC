import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
gw = ues.get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
pc = unreal.GameplayStatics.get_player_controller(gw, 0)
print("PAWN", pawn.get_actor_location(), pawn.get_actor_rotation())
print("CTRL", pc.get_control_rotation())
cm = pc.player_camera_manager
print("CAM", cm.get_camera_location(), cm.get_camera_rotation())

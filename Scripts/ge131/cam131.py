import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=pc.get_controlled_pawn()
print("pawn", pawn.get_actor_location(), pc.get_control_rotation())
cm=unreal.GameplayStatics.get_player_camera_manager(w,0)
print("cam", cm.get_camera_location(), cm.get_camera_rotation())

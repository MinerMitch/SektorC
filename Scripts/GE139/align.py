import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
print("controlled", pawn.get_actor_label(), pawn.get_actor_location(), "yaw", pawn.get_actor_rotation().yaw)
print("ctrl", pc.get_control_rotation())
pcm = pc.player_camera_manager
print("cam", pcm.get_camera_location(), pcm.get_camera_rotation())
# align camera behind player looking along track
pc.set_control_rotation(unreal.Rotator(0.0, -8.0, -34.7))
print("ctrl set", pc.get_control_rotation())

import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
p=pc.get_controlled_pawn()
print('pawn', p.get_actor_location(), pc.get_control_rotation())
cm=pc.player_camera_manager
print('cam', cm.get_camera_location(), cm.get_camera_rotation())

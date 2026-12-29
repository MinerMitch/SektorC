import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
r = pc.get_control_rotation()
pc.set_control_rotation(unreal.Rotator(0.0, 6.0, r.yaw + 12.0))
print('yaw', r.yaw + 12.0)

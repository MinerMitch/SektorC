import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-20.0, yaw=76.0))
print("set", pc.get_controlled_pawn().get_actor_location())

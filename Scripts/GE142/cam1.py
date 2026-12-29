import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(w, "ShowFlag.Splines 0")
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
sa = pawn.get_component_by_class(unreal.SpringArmComponent)
sa.set_editor_property("target_arm_length", 450.0)
pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-4.0, yaw=62.0))

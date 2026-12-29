import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(w, "ShowFlag.Splines 0")
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
sa = pawn.get_component_by_class(unreal.SpringArmComponent)
sa.set_editor_property("target_arm_length", 1100.0)
pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-22.0, yaw=78.0))
cm = pc.player_camera_manager
cl = cm.get_camera_location()
print("CAM (%.0f, %.0f, %.0f) rot %s" % (cl.x, cl.y, cl.z, cm.get_camera_rotation()))
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE142/shots/01d.png")
print("SHOT")

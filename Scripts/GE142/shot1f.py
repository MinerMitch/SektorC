import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
print("CTRL", pc.get_control_rotation())
cm = pc.player_camera_manager
cl = cm.get_camera_location()
print("CAM (%.0f, %.0f, %.0f) rot %s" % (cl.x, cl.y, cl.z, cm.get_camera_rotation()))
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE142/shots/01d.png")
print("SHOT")

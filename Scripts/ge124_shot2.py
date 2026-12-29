import unreal
ed_sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ed_sub.set_level_viewport_camera_info(unreal.Vector(-15250.0, -7300.0, 2080.0), unreal.Rotator(0.0, -10.0, -145.0))
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, "ge124_02_offroad_closeup.png")
print("SHOT2_SENT")
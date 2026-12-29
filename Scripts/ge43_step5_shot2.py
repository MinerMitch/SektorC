import unreal
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
# Look across the park green area near (-11757, -11757, 1710) where PCG grass & trees sit
cam_loc = unreal.Vector(-11350.0, -11450.0, 1920.0)
target = unreal.Vector(-12250.0, -12150.0, 1780.0)
rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, target)
UES.set_level_viewport_camera_info(cam_loc, rot)
LES.editor_set_viewport_realtime(True)
LES.editor_invalidate_viewports()
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, r"D:\SektorC\Screenshots\ge43_pcg_park_closeup.png")
LES.editor_invalidate_viewports()
print("SHOT2_REQUESTED")

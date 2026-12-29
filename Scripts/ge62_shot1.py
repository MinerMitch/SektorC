
import unreal, os
os.makedirs(r"D:\SektorC\Screenshots", exist_ok=True)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

# Save current camera
orig_loc, orig_rot = UES.get_level_viewport_camera_info()
print("ORIG_CAM:", orig_loc, orig_rot)

# Shot 1: Close-up of Fichte (-20305, 32574, 607) + Deciduous (-19355, 31874, 572)
mid = unreal.Vector(-19830.0, 32224.0, 1150.0)
cam1 = unreal.Vector(-18550.0, 33650.0, 1180.0)
rot1 = unreal.MathLibrary.find_look_at_rotation(cam1, mid)
UES.set_level_viewport_camera_info(cam1, rot1)
LES.editor_set_viewport_realtime(True)
LES.editor_invalidate_viewports()
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, r"D:\SektorC\Screenshots\ge62_uhd_winter_closeup.png")
LES.editor_invalidate_viewports()
print("SHOT1_OK")


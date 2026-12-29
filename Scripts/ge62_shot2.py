
import unreal
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

# Shot 2: Street & park overview in L_Schlossberg
cam2 = unreal.Vector(-16950.0, -8120.0, 2260.0)
tgt2 = unreal.Vector(-16046.0, -7234.0, 2000.0)
rot2 = unreal.MathLibrary.find_look_at_rotation(cam2, tgt2)
UES.set_level_viewport_camera_info(cam2, rot2)
LES.editor_set_viewport_realtime(True)
LES.editor_invalidate_viewports()
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, r"D:\SektorC\Screenshots\ge62_uhd_winter_overview.png")
LES.editor_invalidate_viewports()
print("SHOT2_OK")


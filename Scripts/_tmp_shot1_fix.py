
import unreal

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

# Open street-side angle looking at the stepped Porphyr Stuetzmauer at (7964, -9560, 1303)
tgt = unreal.Vector(7964.0, -9560.0, 1460.0)
cam = unreal.Vector(7964.0 + 1150.0, -9560.0 + 950.0, 1720.0)
rot = unreal.MathLibrary.find_look_at_rotation(cam, tgt)

UES.set_level_viewport_camera_info(cam, rot)
LES.editor_set_viewport_realtime(True)
LES.editor_invalidate_viewports()
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, r"D:\SektorC\Screenshots\schlossberg_mauern_zaeune.png")
LES.editor_invalidate_viewports()
print("SHOT1_FIXED_TRIGGERED")


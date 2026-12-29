import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
# Salzstrasse street level looking along the street with buildings, snow, shadows & sky
cam1 = unreal.Vector(-16400.0, -8600.0, 2320.0)
tgt1 = unreal.Vector(-19500.0, -10800.0, 2250.0)
rot1 = unreal.MathLibrary.find_look_at_rotation(cam1, tgt1)
ues.set_level_viewport_camera_info(cam1, rot1)
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, r"D:\SektorC\Screenshots\ge71\01_mittag_hell_salzstrasse.png")
print("VP_SHOT1_TRIGGERED")

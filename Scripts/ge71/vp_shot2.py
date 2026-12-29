import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
# Elevated overview over Schlossberg streets, houses, snow & sky
cam2 = unreal.Vector(-3200.0, -13800.0, 2850.0)
tgt2 = unreal.Vector(-6200.0, -16800.0, 1750.0)
rot2 = unreal.MathLibrary.find_look_at_rotation(cam2, tgt2)
ues.set_level_viewport_camera_info(cam2, rot2)
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, r"D:\SektorC\Screenshots\ge71\02_mittag_hell_uebersicht.png")
print("VP_SHOT2_TRIGGERED")

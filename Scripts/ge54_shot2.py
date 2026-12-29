
import unreal, time
les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
# Elevated Schlossberg overview looking across roofs, winter trees, snow landscape & Schlossteich
les.set_level_viewport_camera_info(
    unreal.Vector(-26000.0, -16000.0, 9500.0),
    unreal.Rotator(0.0, -28.0, 32.0)
)
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, r"C:\Users\heini\Downloads\ge54_winter_overview.png")
print("Requested Shot 2: ge54_winter_overview.png")


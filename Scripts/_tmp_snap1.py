import unreal
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, r"D:SektorCScreenshotsschlossberg_mauern_zaeune.png")
LES.editor_invalidate_viewports()
print("SNAP_TRIGGERED")

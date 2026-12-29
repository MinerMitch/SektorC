import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "C:/Users/heini/ge133_stage/pie_salz_ui.png")
print("SHOT_CMD")

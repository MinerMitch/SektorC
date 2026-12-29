import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE139/shots/01_spieler_sachsenring_start.png")
print("shot requested")

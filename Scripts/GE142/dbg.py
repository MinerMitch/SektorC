import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(w, "ShowFlag.Splines 0")
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE142/shots/dbg_sports.png")
print("SHOT")

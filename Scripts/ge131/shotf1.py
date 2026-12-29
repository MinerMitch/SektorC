import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(w, "HighResShot 1920x1080 filename=D:/SektorC/Screenshots/ge131/final/01_salzstrasse_start.png")
print("shot")


import unreal, os
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
name=os.environ.get("GE131_SHOT","shot.png")
unreal.SystemLibrary.execute_console_command(w, "HighResShot 1920x1080 filename=D:/SektorC/Screenshots/ge131/"+name)
print("shot", name)

import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
name=open("D:/SektorC/Scripts/ge131/shotname.txt").read().strip()
unreal.SystemLibrary.execute_console_command(w, "HighResShot 1920x1080 filename=D:/SektorC/Screenshots/ge131/"+name)
print("shot", name)

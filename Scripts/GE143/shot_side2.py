import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
unreal.SystemLibrary.execute_console_command(w, "HighResShot 1920x1080 filename=C:/Users/heini/ge143_editor_side.png")
print("CMD")


import unreal
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("LOAD", les.load_level("/Game/SektorC/Maps/L_Schlossberg"))
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("WORLD", w.get_path_name() if w else None)



import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
print("POLL", les.is_in_play_in_editor(), w.get_path_name() if w else None)

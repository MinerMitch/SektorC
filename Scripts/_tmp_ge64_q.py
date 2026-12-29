import unreal
LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
print("PIE",LES.is_in_play_in_editor(),"G",UES.get_game_world(),"E",UES.get_editor_world())
print("CUR",LES.get_current_level())


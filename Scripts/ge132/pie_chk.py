import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE_AFTER_END:", les.is_in_play_in_editor())

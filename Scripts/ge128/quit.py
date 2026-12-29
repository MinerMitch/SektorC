import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("in_pie", les.is_in_play_in_editor())
print("dirty_maps", len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
print("dirty_content", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))
unreal.SystemLibrary.quit_editor()
print("quit requested")

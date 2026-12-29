import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
print("DIRTY_MAPS", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print("DIRTY_CONTENT", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])

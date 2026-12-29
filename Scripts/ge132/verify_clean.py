import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
dirty = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"IN_PIE={les.is_in_play_in_editor()} DIRTY_CONTENT={len(dirty)} DIRTY_MAPS={len(dirty_maps)}")

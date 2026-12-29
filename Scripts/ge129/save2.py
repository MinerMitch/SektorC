import unreal
print("save", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))
print("dirty_maps", len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()), "dirty_content", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))
print("pie", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())

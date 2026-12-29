import unreal
pk=unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
ct=unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print("dirty maps", [p.get_name() for p in pk])
print("dirty content", [p.get_name() for p in ct])
print("pie", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())

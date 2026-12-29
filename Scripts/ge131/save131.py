import unreal
print([p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print([p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
ok=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("saved level", ok)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("after", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()], [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])

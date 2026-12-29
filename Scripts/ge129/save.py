
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("world", w.get_name(), "pie", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
print("dirty maps before", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print("dirty content before", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
print("save content", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))
print("save map", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
print("dirty maps after", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print("dirty content after", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])

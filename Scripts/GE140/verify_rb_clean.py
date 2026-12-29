
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE:", les.is_in_play_in_editor())
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("DIRTY_MAPS:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
print("DIRTY_CONTENT:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))


import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE:", les.is_in_play_in_editor())

# Save any dirty assets/maps
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
dirty_content = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print("DIRTY_MAPS:", len(dirty_maps))
print("DIRTY_CONTENT:", len(dirty_content))

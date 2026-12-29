
import unreal, time
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE_BEFORE", les.is_in_play_in_editor())
n = unreal.unregister_tick_callbacks_for_module("__main__")
print("UNREGISTERED", n)
print("DIRTY_MAPS", len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
print("DIRTY_CONTENT", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))

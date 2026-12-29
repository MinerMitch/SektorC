
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE=%s" % les.is_in_play_in_editor())
print("DIRTY_MAPS=%s" % len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
print("DIRTY_CONTENT=%s" % len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))
n = unreal.unregister_tick_callbacks_for_module("__main__")
print("REMAINING_CALLBACKS_REMOVED", n)


import unreal
print([n for n in dir(unreal) if "slate" in n.lower() or "tick_callback" in n.lower() or "callback" in n.lower()])
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
print("DIRTY_MAPS", len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
print("DIRTY_CONTENT", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))
for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
    print("DM", p.get_name())
for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages():
    print("DC", p.get_name())

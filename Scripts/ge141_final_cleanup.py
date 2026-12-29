import unreal
unreg = unreal.unregister_tick_callbacks_for_module("__main__")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    les.editor_request_end_play()
in_pie = les.is_in_play_in_editor()
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
dirty_content = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print(f"CLEANUP_OK | UNREGISTERED={unreg} | IN_PIE={in_pie} | DIRTY_MAPS={len(dirty_maps)} | DIRTY_CONTENT={len(dirty_content)}")

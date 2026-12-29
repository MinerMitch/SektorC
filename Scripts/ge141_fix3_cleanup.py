import unreal

unreg = unreal.unregister_tick_callbacks_for_module('__main__')
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    les.editor_request_end_play()

# Save any dirty packages/maps cleanly
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)

dirty_maps = len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
dirty_content = len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())
m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')
two_sided = m.get_editor_property('two_sided') if m else None

print(f"UNREGISTERED={unreg} | IN_PIE={les.is_in_play_in_editor()} | DIRTY_MAPS={dirty_maps} | DIRTY_CONTENT={dirty_content} | TWO_SIDED={two_sided}")

import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    les.editor_request_end_play()

# Save current level and all dirty content packages
saved_level = les.save_current_level()
saved_all = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)

dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
dirty_content = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
in_pie = les.is_in_play_in_editor()

print(f"SAVED_LEVEL={saved_level} SAVED_ALL={saved_all}")
print(f"IN_PIE={in_pie}")
print(f"DIRTY_MAPS={len(dirty_maps)}")
print(f"DIRTY_CONTENT={len(dirty_content)}")

# Verify final water actor assignments and one-sided materials
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if lbl in ('SM_Karte_v5_Wasser', 'SM_Leipzig_Wasser_OSM'):
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        for i in range(smc.get_num_materials()):
            m = smc.get_material(i)
            base = m.get_base_material() if m else None
            ts = base.get_editor_property('two_sided') if base else None
            print(f"VERIFY: {lbl}[{i}] = {m.get_path_name() if m else None} | two_sided={ts} | col={smc.get_collision_enabled()}")

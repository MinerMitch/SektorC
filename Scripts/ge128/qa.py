import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
print("world", w.get_path_name(), "in_pie", les.is_in_play_in_editor())
print("dirty_maps", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print("dirty_content", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = eas.get_all_level_actors()
print("actors", len(actors))
wg = 0; missing = 0; slots = 0
for a in actors:
    if a.get_actor_label() == "SC_SkyLight":
        c = a.get_component_by_class(unreal.SkyLightComponent)
        print("SC_SkyLight.cast_shadows", c.get_editor_property("cast_shadows"))
    for comp in a.get_components_by_class(unreal.MeshComponent):
        for i in range(comp.get_num_materials()):
            slots += 1
            mi = comp.get_material(i)
            if mi is None:
                missing += 1
            elif "WorldGridMaterial" in mi.get_path_name():
                wg += 1
print("material_slots", slots, "worldgrid", wg, "missing", missing)
from collections import Counter
cnt = Counter(a.get_class().get_name() for a in actors)
print({k: v for k, v in cnt.items() if "AAA" in k})
unreal.SystemLibrary.execute_console_command(w, "r.Streaming.PoolSize")

import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
unreal.EditorAssetLibrary.save_asset("/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143", only_if_is_dirty=False)
les.save_current_level()
# dirty
try:
    dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    dirty_content = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
    print("DIRTY_MAPS", len(dirty_maps), [p.get_name() for p in dirty_maps])
    print("DIRTY_CONTENT", len(dirty_content), [p.get_name() for p in dirty_content])
except Exception as e:
    print("dirty err", e)

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "SM_Karte_v5_Wasser":
        c = a.static_mesh_component
        print("WATER", c.static_mesh.get_path_name(), "loc", a.get_actor_location())
        print("mats", [c.get_material(i).get_name() for i in range(c.get_num_materials())])
        print("coll", c.get_collision_enabled())
    if a.get_actor_label() == "HISM_GTA_Bruecken_Fussgaenger":
        c = a.get_components_by_class(unreal.InstancedStaticMeshComponent)[0]
        t = c.get_instance_transform(13, True)
        r = t.rotation.rotator()
        print("BRIDGE", t.translation, "rpy", round(r.roll,2), round(r.pitch,2), round(r.yaw,2), "scale", t.scale3d)
        print("bridge coll", c.get_collision_enabled())

orig = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
print("orig exists", orig is not None)

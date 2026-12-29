
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
print("world", w.get_name(), "pie", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
print("cam", ues.get_level_viewport_camera_info())
print("dirty", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()], [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m=c.static_mesh
        if m and ("GE130" in m.get_path_name() or lb in ("CRO_NWO_Roads_Overlay","SM_Gelaende_NordWest","SM_Gelaende_West","GE118_LeipzigerStr_Asphalt_Ribbon")):
            print(lb, c.get_name(), m.get_path_name(), "vis", c.is_visible(), "hidden", a.is_hidden_ed(), c.get_collision_enabled())
print(unreal.EditorAssetLibrary.list_assets("/Game/SektorC/LeipzigerStrFix_GE130", True, False))

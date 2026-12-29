import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w=ues.get_editor_world()
print("world", w.get_path_name(), "pie", les.is_in_play_in_editor())
keys=["GE118_Leipziger","CRO_NWO_Roads","CRO_ChemnitzWest","SM_Strassen","SM_Gelaende","Flicken","Dashes","Crosswalk","GE130","GE129","GE117"]
for a in sorted(eas.get_all_level_actors(), key=lambda a:a.get_actor_label()):
    lb=a.get_actor_label()
    if any(k.lower() in lb.lower() for k in keys):
        info=[]
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m=c.static_mesh
            mats=[c.get_material(i).get_name() if c.get_material(i) else None for i in range(c.get_num_materials())]
            info.append((c.get_name(), m.get_path_name() if m else None, c.is_visible(), mats[:6]))
        print(lb, "hiddenEd", a.is_hidden_ed(), "hiddenGame", a.get_editor_property("hidden"), info)
ar=unreal.AssetRegistryHelpers.get_asset_registry()
print("GE130 assets", [str(x.package_name) for x in ar.get_assets_by_path("/Game/SektorC/LeipzigerStrFix_GE130", True)])
print("cam", ues.get_level_viewport_camera_info())



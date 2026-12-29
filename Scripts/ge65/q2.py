import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith('SC_Schneefall'):
        c=a.static_mesh_component; m=c.static_mesh
        print(a.get_actor_label(), m.get_path_name(), m.get_bounding_box(), [x.get_path_name() for x in c.get_materials()], c.is_visible())
ar=unreal.AssetRegistryHelpers.get_asset_registry()
for cls in ['NiagaraSystem','ParticleSystem']:
    for d in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Niagara' if cls=='NiagaraSystem' else '/Script/Engine',cls)):
        print(cls,d.package_name)

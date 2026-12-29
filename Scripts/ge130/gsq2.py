import unreal
print([m for m in dir(unreal.GeometryScript_AssetUtils) if "static_mesh" in m])
print([m for m in dir(unreal.GeometryScript_NewAssetUtils) if "static_mesh" in m])
print([m for m in dir(unreal) if "StaticMeshEditor" in m])
for k in ["SM_Gelaende_NordWest","SM_Gelaende_West","CRO_NWO_Roads_Overlay","GE118_LeipzigerStr_Asphalt_Ribbon"]:
    pass
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ["SM_Gelaende_NordWest","SM_Gelaende_West","CRO_NWO_Roads_Overlay","GE118_LeipzigerStr_Asphalt_Ribbon","CRO_ChemnitzWest_Roads"]:
        t=a.get_actor_transform()
        print(a.get_actor_label(), t.translation, t.rotation.rotator(), t.scale3d)

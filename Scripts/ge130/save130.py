import unreal
eas=unreal.EditorAssetLibrary
paths=['/Game/SektorC/LeipzigerStrFix_GE130/SM_GE130_Gelaende_West','/Game/SektorC/LeipzigerStrFix_GE130/SM_GE130_Gelaende_NordWest','/Game/SektorC/LeipzigerStrFix_GE130/SM_GE130_CRO_ChemnitzWest_Roads_Cut','/Game/SektorC/LeipzigerStrFix_GE130/SM_GE130_CRO_NWO_Roads_Overlay_Cut2','/Game/SektorC/LeipzigerStrFix_GE130/SM_GE130_CRO_NWO_Roads_Overlay_Bool']
for p in paths:
    print("save", p, eas.save_asset(p, only_if_is_dirty=False))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("save map", les.save_current_level())
print("save dirty", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))
for p in paths:
    a=eas.load_asset(p)
    print(p, a.get_num_triangles(0) if a else None)

import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
print("world", w.get_path_name())
print("in_pie", les.is_in_play_in_editor())
dm = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print("dirty_maps", [p.get_name() for p in dm])
print("dirty_content", [p.get_name() for p in dc])
for cls in ["SektorCTrafficVehicle","SektorCPedestrian","SektorCCrowdManager","SektorCTrafficManager","SektorCTrafficLane","SektorCSidewalkSpline"]:
    print(cls, hasattr(unreal, cls))
abp = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
print("abp", abp)

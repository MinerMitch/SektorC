import unreal
L = unreal.BlueprintEditorLibrary
for np, p in [("/Game/CitySampleVehicles/vehicle05_Car/Rig/ABP_vehCar_vehicle05.ABP_vehCar_vehicle05:AnimGraph.AnimGraphNode_Slot_1", "/Game/CitySampleVehicles/vehicle05_Car/Rig/ABP_vehCar_vehicle05"),
              ("/Game/CitySampleVehicles/Rig/ABP_Vehicle.ABP_Vehicle:AnimGraph.AnimGraphNode_Slot_1", "/Game/CitySampleVehicles/Rig/ABP_Vehicle")]:
    s = unreal.find_object(None, np)
    orig = s.get_editor_property("tag")
    s.set_editor_property("tag", "GE128_Tmp")
    s.set_editor_property("tag", orig)
    a = unreal.load_asset(p)
    L.compile_blueprint(a)
    print(p, "tag", repr(s.get_editor_property("tag")), a.status)
pk = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print("dirty", [x.get_name() for x in pk])
print("saved", unreal.EditorLoadingAndSavingUtils.save_packages(pk, False))
print("dirty_content", [x.get_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])

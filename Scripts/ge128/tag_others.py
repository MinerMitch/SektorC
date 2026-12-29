import unreal
L = unreal.BlueprintEditorLibrary
targets = ["/Game/CitySampleCrowd/Character/Shared/Rig/ABP_CrowdCharacter_Head",
         "/Game/CitySampleVehicles/Rig/ABP_Vehicle",
         "/Game/CitySampleVehicles/vehicle05_Car/Rig/ABP_vehCar_vehicle05"]
slots = [o for o in unreal.ObjectIterator(unreal.AnimGraphNode_Slot)]
for p in targets:
    name = p.split("/")[-1]
    mine = [s for s in slots if s.get_path_name().startswith(p + "." + name + ":") and "ExecuteUbergraph" not in s.get_path_name()]
    print(p, "slot nodes", [s.get_path_name() for s in mine])
    for s in mine:
        orig = s.get_editor_property("tag")
        s.set_editor_property("tag", "GE128_Tmp")
        s.set_editor_property("tag", orig)
        print("  tag restored", repr(s.get_editor_property("tag")))
    a = unreal.load_asset(p)
    L.compile_blueprint(a)
    print("  status", a.status)
print("dirty_content", [x.get_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])

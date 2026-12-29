import unreal
L = unreal.BlueprintEditorLibrary
for p in ["/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed",
         "/Game/CitySampleCrowd/Character/Shared/Rig/ABP_CrowdCharacter_Head",
         "/Game/CitySampleVehicles/Rig/ABP_Vehicle",
         "/Game/CitySampleVehicles/vehicle05_Car/Rig/ABP_vehCar_vehicle05"]:
    a = unreal.load_asset(p)
    before = list(L.list_member_variable_names(a))
    ok = L.add_member_variable(a, "GE128_TmpRecompile", L.get_basic_type_by_name("bool"))
    L.compile_blueprint(a)
    L.remove_unused_variables(a)
    L.compile_blueprint(a)
    after = list(L.list_member_variable_names(a))
    print(p, "added", ok, "vars_before", len(before), "vars_after", len(after), "tmp_left", "GE128_TmpRecompile" in [str(x) for x in after], a.status)
print("dirty_content", [x.get_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])

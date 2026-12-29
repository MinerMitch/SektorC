import unreal
for p in ["/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed","/Game/CitySampleCrowd/Character/Shared/Rig/ABP_CrowdCharacter_Head","/Game/CitySampleVehicles/Rig/ABP_Vehicle","/Game/CitySampleVehicles/vehicle05_Car/Rig/ABP_vehCar_vehicle05"]:
    ex=[]
    for o in unreal.ObjectIterator(unreal.Object):
        pn = unreal.SystemLibrary.get_path_name(o)
        if pn.startswith(p + ".") and "AnimBlueprintExtension" in o.get_class().get_name():
            ex.append(o.get_class().get_name())
    print(p, sorted(ex))
print("dirty", [x.get_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])

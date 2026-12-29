import unreal
paths = ["/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed",
         "/Game/CitySampleCrowd/Character/Shared/Rig/ABP_CrowdCharacter_Head",
         "/Game/CitySampleVehicles/Rig/ABP_Vehicle",
         "/Game/CitySampleVehicles/vehicle05_Car/Rig/ABP_vehCar_vehicle05"]
aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
for p in paths:
    a = unreal.load_asset(p)
    if not a:
        print("missing", p); continue
    unreal.BlueprintEditorLibrary.compile_blueprint(a)
    print(p, "status", a.get_editor_property("status") if hasattr(a, "get_editor_property") else "?")

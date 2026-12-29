import unreal
L = unreal.BlueprintEditorLibrary
for p in ["/Game/CitySampleCrowd/Character/Shared/Rig/ABP_CrowdCharacter_Head", "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed"]:
    a = unreal.load_asset(p)
    print(p, [str(x) for x in L.list_member_variable_names(a)])

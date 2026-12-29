import unreal
for p in ["/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed","/Game/CitySampleCrowd/Character/Shared/Rig/ABP_CrowdCharacter_Head","/Game/CitySampleVehicles/Rig/ABP_Vehicle","/Game/CitySampleVehicles/vehicle05_Car/Rig/ABP_vehCar_vehicle05"]:
    a=unreal.load_asset(p)
    print(p, a.status if a else None)
slots=[o for o in unreal.ObjectIterator(unreal.AnimGraphNode_Slot)]
for s in slots:
    pn=s.get_path_name()
    if 'ExecuteUbergraph' in pn: continue
    if any(k in pn for k in ['ABP_Unarmed','ABP_CrowdCharacter_Head','ABP_Vehicle','ABP_vehCar_vehicle05']):
        print('slot', pn, repr(s.get_editor_property('tag')))

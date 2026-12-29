import unreal
for p in ['/Game/Input/IMC_Default','/Game/Input/IMC_MouseLook','/Game/VehicleTemplate/Input/IMC_Vehicle_Default']:
    imc=unreal.load_asset(p)
    if not imc: print('missing',p); continue
    try:
        maps=list(imc.get_editor_property('default_key_mappings').get_editor_property('mappings'))
    except Exception as e:
        print('err',e); maps=list(imc.get_editor_property('mappings'))
    print(p, len(maps))
    for mp in maps:
        a=mp.get_editor_property('action'); k=mp.get_editor_property('key')
        print('  ', a.get_name() if a else None, k.get_editor_property('key_name'))

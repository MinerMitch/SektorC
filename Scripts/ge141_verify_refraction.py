import unreal
m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')
print(f"MASTER: {m.get_path_name()} two_sided={m.get_editor_property('two_sided')} refraction_method={m.get_editor_property('refraction_method')}")
for p in ['/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich', '/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz']:
    mi = unreal.load_asset(p)
    par = mi.get_editor_property('parent')
    ior = unreal.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mi, 'RefractionIOR')
    fade = unreal.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mi, 'RefractionFadeDistance')
    nstr = unreal.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mi, 'NormalStrength')
    print(f"MI: {p} parent={par.get_name() if par else None} IOR={ior:.2f} Fade={fade:.1f} NormalStrength={nstr:.2f}")

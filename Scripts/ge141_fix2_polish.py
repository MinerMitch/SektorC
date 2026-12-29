import unreal
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

lake_mi = unreal.load_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich')
# Slightly higher Variation Amount (0.82) & Variation Scale (3400) to eliminate distant diagonal tiling completely,
# and RefractionIOR = 1.18 (crisp visible wave bending on submerged legs/shoreline without smearing)
mel.set_material_instance_scalar_parameter_value(lake_mi, 'Variation Amount', 0.82)
mel.set_material_instance_scalar_parameter_value(lake_mi, 'Variation Scale', 3400.0)
mel.set_material_instance_scalar_parameter_value(lake_mi, 'RefractionIOR', 1.18)
mel.set_material_instance_scalar_parameter_value(lake_mi, 'NormalStrength', 1.55)
mel.update_material_instance(lake_mi)
eal.save_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich', only_if_is_dirty=False)

river_mi = unreal.load_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz')
mel.set_material_instance_scalar_parameter_value(river_mi, 'RefractionIOR', 1.20)
mel.set_material_instance_scalar_parameter_value(river_mi, 'NormalStrength', 1.65)
mel.update_material_instance(river_mi)
eal.save_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz', only_if_is_dirty=False)
print("POLISH_OK")

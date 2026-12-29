import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

# Lake (Schlossteich): rich deep opacity (0.88) + crisp waves (NormalStrength=1.45) + exact clean PixelNormalOffset refraction (1.14)
lake_mi = unreal.load_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich')
lake_scalars = {
    'Water Scale': 460.0,
    'Wave Speed': 0.35,
    'Variation Scale': 2800.0,
    'Variation Speed': 0.18,
    'Variation Noise': 0.45,
    'Variation Noise Speed': 0.45,
    'Variation Amount': 0.70,
    'Variation Noise Scale': 420.0,
    'Main Roughness': 0.03,
    'Variant Roughness': 0.06,
    'BaseOpacity': 0.88,
    'Water Height': 0.0,
    'Water Depth': 140.0,
    'Shore Depth': 55.0,
    'Minimum Shore Opacity': 0.28,
    'Depth Power': 0.55,
    'Reflection Multiply': 1.85,
    'RefractionIOR': 1.14,
    'RefractionFadeDistance': 5.0,
    'NormalStrength': 1.45,
}
lake_vectors = {
    'WaterColor A': [0.008, 0.036, 0.056, 1.0],
    'WaterColor B': [0.016, 0.050, 0.050, 1.0],
    'DeepWater':    [0.005, 0.020, 0.036, 1.0],
    'ShallowWater': [0.026, 0.056, 0.048, 1.0],
}
for k, v in lake_scalars.items():
    mel.set_material_instance_scalar_parameter_value(lake_mi, k, float(v))
for k, v in lake_vectors.items():
    mel.set_material_instance_vector_parameter_value(lake_mi, k, unreal.LinearColor(*v))
mel.update_material_instance(lake_mi)
eal.save_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich', only_if_is_dirty=False)

# River (Chemnitz): rich flowing World-Space water (0.87) + crisp waves (NormalStrength=1.55) + exact clean PixelNormalOffset refraction (1.16)
river_mi = unreal.load_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz')
river_scalars = {
    'Water Scale': 210.0,
    'Wave Speed': 0.65,
    'Variation Scale': 950.0,
    'Variation Speed': 0.42,
    'Variation Noise': 0.40,
    'Variation Noise Speed': 0.65,
    'Variation Amount': 0.65,
    'Variation Noise Scale': 170.0,
    'Main Roughness': 0.035,
    'Variant Roughness': 0.070,
    'BaseOpacity': 0.87,
    'Water Height': 0.0,
    'Water Depth': 110.0,
    'Shore Depth': 45.0,
    'Minimum Shore Opacity': 0.30,
    'Depth Power': 0.52,
    'Reflection Multiply': 1.80,
    'RefractionIOR': 1.16,
    'RefractionFadeDistance': 4.0,
    'NormalStrength': 1.55,
}
river_vectors = {
    'WaterColor A': [0.010, 0.036, 0.048, 1.0],
    'WaterColor B': [0.018, 0.048, 0.044, 1.0],
    'DeepWater':    [0.007, 0.022, 0.030, 1.0],
    'ShallowWater': [0.032, 0.054, 0.042, 1.0],
}
for k, v in river_scalars.items():
    mel.set_material_instance_scalar_parameter_value(river_mi, k, float(v))
for k, v in river_vectors.items():
    mel.set_material_instance_vector_parameter_value(river_mi, k, unreal.LinearColor(*v))
mel.update_material_instance(river_mi)
eal.save_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz', only_if_is_dirty=False)

print("SWEETSPOT_APPLIED_OK")

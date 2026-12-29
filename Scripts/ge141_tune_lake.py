import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

mi_path = '/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich'
mi = unreal.load_asset(mi_path)
assert mi

scalars = {
    'Water Scale': 260.0,
    'Wave Speed': 0.35,
    'Variation Scale': 1400.0,
    'Variation Speed': 0.22,
    'Variation Noise': 0.35,
    'Variation Noise Speed': 0.55,
    'Variation Amount': 0.50,
    'Variation Noise Scale': 220.0,
    'Variation Blend Power': 1.2,
    'Variation Blend Mult': 1.0,
    'Variant Roughness': 0.04,
    'Main Roughness': 0.02,
    'BaseOpacity': 0.96,
    'Water Height': 0.0,
    'Water Depth': 130.0,
    'Shore Depth': 35.0,
    'Minimum Shore Opacity': 0.22,
    'Depth Power': 0.45,
    'Reflection Multiply': 2.4,
}
vectors = {
    'WaterColor A': [0.005, 0.030, 0.058, 1.0],
    'WaterColor B': [0.012, 0.046, 0.052, 1.0],
    'DeepWater':    [0.004, 0.018, 0.038, 1.0],
    'ShallowWater': [0.022, 0.058, 0.055, 1.0],
}

for k, v in scalars.items():
    mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
for k, v in vectors.items():
    mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v))

mel.update_material_instance(mi)
eal.save_asset(mi_path, only_if_is_dirty=False)
print("TUNED_LAKE_MI_OK")

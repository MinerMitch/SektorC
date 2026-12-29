import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

mi_path = '/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich'
parent_path = '/Game/WaterPlane/Translucent/Materials/M_TranslucentWater'

mi = unreal.load_asset(mi_path)
parent = unreal.load_asset(parent_path)
assert mi and parent

mel.set_material_instance_parent(mi, parent)

# Clear old overrides first by setting clean parameters for M_TranslucentWater
scalars = {
    'Water Scale': 420.0,
    'Wave Speed': 0.35,
    'Variation Scale': 1800.0,
    'Variation Speed': 0.20,
    'Variation Noise': 0.25,
    'Variation Noise Speed': 0.55,
    'Variation Amount': 0.45,
    'Variation Noise Scale': 280.0,
    'Variation Blend Power': 1.2,
    'Variation Blend Mult': 1.0,
    'Variant Roughness': 0.08,
    'Main Roughness': 0.05,
    'BaseOpacity': 0.85,
    'Water Height': 0.0,       # No Z offset so shoreline aligns cleanly without clipping!
    'Water Depth': 380.0,      # Matches ~3m real depth of Schlossteich
    'Shore Depth': 55.0,       # Smooth natural shore fade
    'Minimum Shore Opacity': 0.12,
    'Depth Power': 0.75,
    'Reflection Multiply': 1.15,
}
vectors = {
    'WaterColor A': [0.012, 0.048, 0.055, 1.0],
    'WaterColor B': [0.032, 0.085, 0.072, 1.0],
    'DeepWater':    [0.008, 0.028, 0.035, 1.0],
    'ShallowWater': [0.055, 0.125, 0.105, 1.0],
}

for k, v in scalars.items():
    mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
for k, v in vectors.items():
    mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v))

mel.update_material_instance(mi)
eal.save_asset(mi_path, only_if_is_dirty=False)
base = mi.get_base_material()
print(f"UPDATED_LAKE_MI: {mi_path} | parent={parent.get_name()} blend={base.get_editor_property('blend_mode')} two_sided={base.get_editor_property('two_sided')}")

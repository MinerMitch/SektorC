import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

target_dir = '/Game/SektorC/FabWater_GE141'
dst_mat = f'{target_dir}/M_FabWater_Refraction_GE141'

m = unreal.load_asset(dst_mat)
assert m

# Switch to RM_PIXEL_NORMAL_OFFSET (proven crisp waves + strong underwater refraction without flat mirror artifacts!)
m.set_editor_property('two_sided', False)
m.set_editor_property('refraction_method', unreal.RefractionMode.RM_PIXEL_NORMAL_OFFSET)
m.set_editor_property('refraction_depth_bias', 0.0)

# Disconnect custom MP_SPECULAR so M_TranslucentWater uses its natural Fresnel/Reflection lighting
spec_node = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_SPECULAR)
if spec_node:
    mel.delete_material_expression(m, spec_node)

mel.recompile_material(m)
eal.save_asset(dst_mat, only_if_is_dirty=False)
print(f"UPDATED_MASTER: {dst_mat} | two_sided={m.get_editor_property('two_sided')} | refraction_method={m.get_editor_property('refraction_method')}")

def update_mi(path, scalars, vectors):
    mi = unreal.load_asset(path)
    assert mi
    mel.clear_all_material_instance_parameters(mi)
    mel.set_material_instance_parent(mi, m)
    for k, v in scalars.items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in vectors.items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v))
    mel.update_material_instance(mi)
    eal.save_asset(path, only_if_is_dirty=False)
    print("UPDATED_MI:", path)
    return mi

# Schlossteich: rich, fuller water opacity & color (not glassy/invisible!), crisp waves & strong visible refraction!
update_mi(
    f'{target_dir}/MI_FabWater_Lake_Schlossteich',
    scalars={
        'Water Scale': 420.0,
        'Wave Speed': 0.35,
        'Variation Scale': 2600.0,
        'Variation Speed': 0.18,
        'Variation Noise': 0.45,
        'Variation Noise Speed': 0.45,
        'Variation Amount': 0.68,
        'Variation Noise Scale': 380.0,
        'Variation Blend Power': 1.2,
        'Variation Blend Mult': 1.0,
        'Main Roughness': 0.035,
        'Variant Roughness': 0.070,
        'BaseOpacity': 0.86,
        'Water Height': 0.0,
        'Water Depth': 140.0,
        'Shore Depth': 42.0,
        'Minimum Shore Opacity': 0.22,
        'Depth Power': 0.55,
        'Reflection Multiply': 1.85,
        'RefractionIOR': 1.42,
        'RefractionFadeDistance': 8.0,
        'NormalStrength': 1.85,
    },
    vectors={
        'WaterColor A': [0.010, 0.042, 0.064, 1.0],
        'WaterColor B': [0.018, 0.058, 0.058, 1.0],
        'DeepWater':    [0.006, 0.024, 0.042, 1.0],
        'ShallowWater': [0.028, 0.060, 0.052, 1.0],
    }
)

# Chemnitz river: rich flowing World-Space water (GE143 raised mesh untouched!) + strong visible refraction!
update_mi(
    f'{target_dir}/MI_FabWater_River_Chemnitz',
    scalars={
        'Water Scale': 200.0,
        'Wave Speed': 0.65,
        'Variation Scale': 900.0,
        'Variation Speed': 0.42,
        'Variation Noise': 0.42,
        'Variation Noise Speed': 0.65,
        'Variation Amount': 0.65,
        'Variation Noise Scale': 160.0,
        'Variation Blend Power': 1.1,
        'Variation Blend Mult': 1.0,
        'Main Roughness': 0.040,
        'Variant Roughness': 0.075,
        'BaseOpacity': 0.85,
        'Water Height': 0.0,
        'Water Depth': 125.0,
        'Shore Depth': 32.0,
        'Minimum Shore Opacity': 0.22,
        'Depth Power': 0.52,
        'Reflection Multiply': 1.75,
        'RefractionIOR': 1.48,
        'RefractionFadeDistance': 6.0,
        'NormalStrength': 2.00,
    },
    vectors={
        'WaterColor A': [0.012, 0.040, 0.052, 1.0],
        'WaterColor B': [0.022, 0.054, 0.048, 1.0],
        'DeepWater':    [0.008, 0.024, 0.034, 1.0],
        'ShallowWater': [0.034, 0.058, 0.044, 1.0],
    }
)

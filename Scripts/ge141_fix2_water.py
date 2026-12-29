import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

target_dir = '/Game/SektorC/FabWater_GE141'
src_mat = '/Game/WaterPlane/Translucent/Materials/M_TranslucentWater'
dst_mat = f'{target_dir}/M_FabWater_Refraction_GE141'

# Rebuild M_FabWater_Refraction_GE141 cleanly from M_TranslucentWater
if eal.does_asset_exist(dst_mat):
    eal.delete_asset(dst_mat)
assert eal.duplicate_asset(src_mat, dst_mat), "Failed to duplicate M_TranslucentWater"

m = unreal.load_asset(dst_mat)
assert m

# Strictly one-sided, translucent surface lighting, true physical Index Of Refraction (IOR)!
m.set_editor_property('two_sided', False)
m.set_editor_property('refraction_method', unreal.RefractionMode.RM_INDEX_OF_REFRACTION)
m.set_editor_property('refraction_depth_bias', 0.0)

def add_expr(cls, x, y):
    return mel.create_material_expression(m, cls, x, y)

# 1. Specular parameter for crisp wet water sheen
p_spec = add_expr(unreal.MaterialExpressionScalarParameter, 1050, 560)
p_spec.set_editor_property('parameter_name', 'WaterSpecular')
p_spec.set_editor_property('default_value', 0.85)
mel.connect_material_property(p_spec, '', unreal.MaterialProperty.MP_SPECULAR)

# 2. NormalStrength multiplier on MP_NORMAL so waves visibly refract underwater geometry
orig_n_node = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)
orig_n_out  = mel.get_material_property_input_node_output_name(m, unreal.MaterialProperty.MP_NORMAL)
if orig_n_node:
    p_nstr = add_expr(unreal.MaterialExpressionScalarParameter, 1050, 760)
    p_nstr.set_editor_property('parameter_name', 'NormalStrength')
    p_nstr.set_editor_property('default_value', 1.85)

    n_custom = add_expr(unreal.MaterialExpressionCustom, 1300, 720)
    n_custom.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    n_custom.set_editor_property('description', 'ScaleNormalXY')
    n_custom.set_editor_property('code', 'return normalize(float3(N.rg * Strength, max(N.b, 0.001)));')
    ci1 = unreal.CustomInput(); ci1.set_editor_property('input_name', 'N')
    ci2 = unreal.CustomInput(); ci2.set_editor_property('input_name', 'Strength')
    n_custom.set_editor_property('inputs', [ci1, ci2])
    mel.connect_material_expressions(orig_n_node, orig_n_out, n_custom, 'N')
    mel.connect_material_expressions(p_nstr, '', n_custom, 'Strength')
    mel.connect_material_property(n_custom, '', unreal.MaterialProperty.MP_NORMAL)

# 3. True physical Water Refraction: Lerp(1.0, RefractionIOR, DepthFade(RefractionFadeDistance))
c_one = add_expr(unreal.MaterialExpressionConstant, 800, 920)
c_one.set_editor_property('r', 1.0)

p_ior = add_expr(unreal.MaterialExpressionScalarParameter, 800, 1020)
p_ior.set_editor_property('parameter_name', 'RefractionIOR')
p_ior.set_editor_property('default_value', 1.33)

p_fade = add_expr(unreal.MaterialExpressionScalarParameter, 800, 1140)
p_fade.set_editor_property('parameter_name', 'RefractionFadeDistance')
p_fade.set_editor_property('default_value', 6.0)

df = add_expr(unreal.MaterialExpressionDepthFade, 1050, 1100)
mel.connect_material_expressions(c_one, '', df, 'Opacity')
mel.connect_material_expressions(p_fade, '', df, 'FadeDistance')

lerp_ref = add_expr(unreal.MaterialExpressionLinearInterpolate, 1300, 1000)
mel.connect_material_expressions(c_one, '', lerp_ref, 'A')
mel.connect_material_expressions(p_ior, '', lerp_ref, 'B')
mel.connect_material_expressions(df, '', lerp_ref, 'Alpha')

mel.connect_material_property(lerp_ref, '', unreal.MaterialProperty.MP_REFRACTION)

mel.recompile_material(m)
eal.save_asset(dst_mat, only_if_is_dirty=False)
print(f"REBUILT_MASTER: {dst_mat} | two_sided={m.get_editor_property('two_sided')} | refraction_method={m.get_editor_property('refraction_method')}")

def configure_mi(path, scalars, vectors):
    mi = unreal.load_asset(path)
    assert mi, f"Missing {path}"
    mel.clear_all_material_instance_parameters(mi)
    mel.set_material_instance_parent(mi, m)
    for k, v in scalars.items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in vectors.items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v))
    mel.update_material_instance(mi)
    eal.save_asset(path, only_if_is_dirty=False)
    print("CONFIGURED_MI:", path)
    return mi

# Richer, fuller Schlossteich lake water + strong physical IOR=1.33 refraction in shallows!
mi_lake = configure_mi(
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
        'Main Roughness': 0.025,
        'Variant Roughness': 0.055,
        'WaterSpecular': 0.88,
        'BaseOpacity': 0.88,
        'Water Height': 0.0,
        'Water Depth': 135.0,
        'Shore Depth': 45.0,
        'Minimum Shore Opacity': 0.24,
        'Depth Power': 0.55,
        'Reflection Multiply': 2.5,
        'RefractionIOR': 1.33,
        'RefractionFadeDistance': 6.0,
        'NormalStrength': 1.90,
    },
    vectors={
        'WaterColor A': [0.012, 0.048, 0.072, 1.0],
        'WaterColor B': [0.022, 0.068, 0.066, 1.0],
        'DeepWater':    [0.008, 0.032, 0.052, 1.0],
        'ShallowWater': [0.035, 0.072, 0.060, 1.0],
    }
)

# Richer, fuller Chemnitz river water (World-Space, raised GE143 mesh untouched) + strong physical IOR=1.36 refraction!
mi_river = configure_mi(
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
        'Main Roughness': 0.03,
        'Variant Roughness': 0.065,
        'WaterSpecular': 0.85,
        'BaseOpacity': 0.86,
        'Water Height': 0.0,
        'Water Depth': 120.0,
        'Shore Depth': 35.0,
        'Minimum Shore Opacity': 0.25,
        'Depth Power': 0.52,
        'Reflection Multiply': 2.3,
        'RefractionIOR': 1.36,
        'RefractionFadeDistance': 5.0,
        'NormalStrength': 2.10,
    },
    vectors={
        'WaterColor A': [0.014, 0.046, 0.058, 1.0],
        'WaterColor B': [0.026, 0.062, 0.054, 1.0],
        'DeepWater':    [0.010, 0.030, 0.040, 1.0],
        'ShallowWater': [0.042, 0.068, 0.050, 1.0],
    }
)

# Re-verify material slot assignments without touching mesh (keeps SM_Karte_v5_Wasser_GE143!)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if lbl == 'SM_Karte_v5_Wasser':
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        smc.set_material(0, mi_lake)
        smc.set_material(1, mi_river)
        print(f"VERIFIED {lbl} mesh={smc.static_mesh.get_name()} slots=[Lake, River] col={smc.get_collision_enabled()}")
    elif lbl == 'SM_Leipzig_Wasser_OSM':
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        smc.set_material(0, mi_lake)
        print(f"VERIFIED {lbl} slot=[Lake] col={smc.get_collision_enabled()}")

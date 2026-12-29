import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

target_dir = '/Game/SektorC/FabWater_GE141'
src_mat = '/Game/WaterPlane/Translucent/Materials/M_TranslucentWater'
dst_mat = f'{target_dir}/M_FabWater_Refraction_GE141'

# 1. Duplicate M_TranslucentWater cleanly into /Game/SektorC/FabWater_GE141/
if eal.does_asset_exist(dst_mat):
    eal.delete_asset(dst_mat)
assert eal.duplicate_asset(src_mat, dst_mat), "Failed to duplicate M_TranslucentWater"

m = unreal.load_asset(dst_mat)
assert m

# Keep strictly one-sided & translucent, enable PixelNormalOffset refraction!
m.set_editor_property('two_sided', False)
m.set_editor_property('refraction_method', unreal.RefractionMode.RM_PIXEL_NORMAL_OFFSET)
m.set_editor_property('refraction_depth_bias', 0.0)

def add_expr(cls, x, y):
    return mel.create_material_expression(m, cls, x, y)

# Build clean DepthFade-modulated PixelNormalOffset refraction:
# Lerp(1.0, RefractionIOR, DepthFade(FadeDistance=RefractionFadeDistance))
c_one = add_expr(unreal.MaterialExpressionConstant, 800, 900)
c_one.set_editor_property('r', 1.0)

p_ior = add_expr(unreal.MaterialExpressionScalarParameter, 800, 1000)
p_ior.set_editor_property('parameter_name', 'RefractionIOR')
p_ior.set_editor_property('default_value', 1.15)

p_fade = add_expr(unreal.MaterialExpressionScalarParameter, 800, 1120)
p_fade.set_editor_property('parameter_name', 'RefractionFadeDistance')
p_fade.set_editor_property('default_value', 6.0)

df = add_expr(unreal.MaterialExpressionDepthFade, 1050, 1080)
mel.connect_material_expressions(c_one, '', df, 'Opacity')
mel.connect_material_expressions(p_fade, '', df, 'FadeDistance')

lerp_ref = add_expr(unreal.MaterialExpressionLinearInterpolate, 1300, 980)
mel.connect_material_expressions(c_one, '', lerp_ref, 'A')
mel.connect_material_expressions(p_ior, '', lerp_ref, 'B')
mel.connect_material_expressions(df, '', lerp_ref, 'Alpha')

mel.connect_material_property(lerp_ref, '', unreal.MaterialProperty.MP_REFRACTION)

# Also add NormalStrength scalar parameter around existing MP_NORMAL so waves & refraction can be tuned cleanly
orig_n_node = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)
orig_n_out  = mel.get_material_property_input_node_output_name(m, unreal.MaterialProperty.MP_NORMAL)
if orig_n_node:
    p_nstr = add_expr(unreal.MaterialExpressionScalarParameter, 1050, 760)
    p_nstr.set_editor_property('parameter_name', 'NormalStrength')
    p_nstr.set_editor_property('default_value', 1.35)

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

mel.recompile_material(m)
eal.save_asset(dst_mat, only_if_is_dirty=False)
print(f"SAVED_MASTER: {dst_mat} | two_sided={m.get_editor_property('two_sided')} | refraction_method={m.get_editor_property('refraction_method')}")

# 2. Update MI_FabWater_Lake_Schlossteich -> parent M_FabWater_Refraction_GE141
lake_path = f'{target_dir}/MI_FabWater_Lake_Schlossteich'
mi_lake = unreal.load_asset(lake_path)
mel.set_material_instance_parent(mi_lake, m)
lake_scalars = {
    'Water Scale': 480.0,
    'Wave Speed': 0.35,
    'Variation Scale': 2800.0,
    'Variation Speed': 0.18,
    'Variation Noise': 0.45,
    'Variation Noise Speed': 0.45,
    'Variation Amount': 0.70,
    'Variation Noise Scale': 420.0,
    'Variation Blend Power': 1.2,
    'Variation Blend Mult': 1.0,
    'Main Roughness': 0.03,
    'Variant Roughness': 0.06,
    'BaseOpacity': 0.72,
    'Water Height': 0.0,
    'Water Depth': 220.0,
    'Shore Depth': 38.0,
    'Minimum Shore Opacity': 0.12,
    'Depth Power': 0.60,
    'Reflection Multiply': 2.0,
    'RefractionIOR': 1.18,
    'RefractionFadeDistance': 5.0,
    'NormalStrength': 1.45,
}
lake_vectors = {
    'WaterColor A': [0.005, 0.028, 0.052, 1.0],
    'WaterColor B': [0.012, 0.044, 0.048, 1.0],
    'DeepWater':    [0.004, 0.018, 0.035, 1.0],
    'ShallowWater': [0.022, 0.052, 0.048, 1.0],
}
for k, v in lake_scalars.items():
    mel.set_material_instance_scalar_parameter_value(mi_lake, k, float(v))
for k, v in lake_vectors.items():
    mel.set_material_instance_vector_parameter_value(mi_lake, k, unreal.LinearColor(*v))
mel.update_material_instance(mi_lake)
eal.save_asset(lake_path, only_if_is_dirty=False)
print("UPDATED_LAKE_MI:", lake_path)

# 3. Update MI_FabWater_River_Chemnitz -> parent M_FabWater_Refraction_GE141 (clean World-Space, no broken spline-UV foam!)
river_path = f'{target_dir}/MI_FabWater_River_Chemnitz'
mi_river = unreal.load_asset(river_path)
mel.set_material_instance_parent(mi_river, m)
river_scalars = {
    'Water Scale': 210.0,
    'Wave Speed': 0.65,
    'Variation Scale': 950.0,
    'Variation Speed': 0.42,
    'Variation Noise': 0.40,
    'Variation Noise Speed': 0.65,
    'Variation Amount': 0.65,
    'Variation Noise Scale': 170.0,
    'Variation Blend Power': 1.1,
    'Variation Blend Mult': 1.0,
    'Main Roughness': 0.04,
    'Variant Roughness': 0.08,
    'BaseOpacity': 0.70,
    'Water Height': 0.0,
    'Water Depth': 160.0,
    'Shore Depth': 22.0,
    'Minimum Shore Opacity': 0.14,
    'Depth Power': 0.55,
    'Reflection Multiply': 1.85,
    'RefractionIOR': 1.20,
    'RefractionFadeDistance': 4.0,
    'NormalStrength': 1.60,
}
river_vectors = {
    'WaterColor A': [0.008, 0.030, 0.038, 1.0],
    'WaterColor B': [0.016, 0.042, 0.036, 1.0],
    'DeepWater':    [0.006, 0.018, 0.022, 1.0],
    'ShallowWater': [0.030, 0.048, 0.034, 1.0],
}
for k, v in river_scalars.items():
    mel.set_material_instance_scalar_parameter_value(mi_river, k, float(v))
for k, v in river_vectors.items():
    mel.set_material_instance_vector_parameter_value(mi_river, k, unreal.LinearColor(*v))
mel.update_material_instance(mi_river)
eal.save_asset(river_path, only_if_is_dirty=False)
print("UPDATED_RIVER_MI:", river_path)

# Re-verify assignments on SM_Karte_v5_Wasser and SM_Leipzig_Wasser_OSM
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if lbl == 'SM_Karte_v5_Wasser':
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        smc.set_material(0, mi_lake)
        smc.set_material(1, mi_river)
        smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        print("VERIFIED SM_Karte_v5_Wasser slots 0=Lake, 1=River (NoCollision)")
    elif lbl == 'SM_Leipzig_Wasser_OSM':
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        smc.set_material(0, mi_lake)
        smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        print("VERIFIED SM_Leipzig_Wasser_OSM slot 0=Lake (NoCollision)")

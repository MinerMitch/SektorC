import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()

target_dir = '/Game/SektorC/FabWater_GE141'
src_mat_path = '/Game/SektorC/Materials/GTA_Grass/M_GTA_Landscape_Grass'
src_mi_path  = '/Game/SektorC/Materials/GTA_Grass/MI_GTA_Landscape_Grass'
dst_mat_path = f'{target_dir}/M_GTA_Landscape_Grass_Seeboden'
dst_mi_path  = f'{target_dir}/MI_GTA_Landscape_Grass_Seeboden'

# Recreate clean copy of M_GTA_Landscape_Grass in FabWater_GE141
if eal.does_asset_exist(dst_mat_path):
    eal.delete_asset(dst_mat_path)
assert eal.duplicate_asset(src_mat_path, dst_mat_path), "Failed to duplicate M_GTA_Landscape_Grass"

m = unreal.load_asset(dst_mat_path)
assert m

# Grab existing BaseColor & Roughness inputs before rewiring
orig_bc_node = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)
orig_bc_out  = mel.get_material_property_input_node_output_name(m, unreal.MaterialProperty.MP_BASE_COLOR)
orig_rg_node = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_ROUGHNESS)
orig_rg_out  = mel.get_material_property_input_node_output_name(m, unreal.MaterialProperty.MP_ROUGHNESS)
print(f"ORIG_BC={orig_bc_node.get_name()}.{orig_bc_out} ORIG_RG={orig_rg_node.get_name()}.{orig_rg_out}")

def add_expr(cls, x, y):
    return mel.create_material_expression(m, cls, x, y)

# Custom HLSL node to compute crisp, parameter-driven Schlossteich lakebed mask (Z + XY bounds)
wp = add_expr(unreal.MaterialExpressionWorldPosition, 1200, 600)

custom = add_expr(unreal.MaterialExpressionCustom, 1500, 600)
custom.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1)
custom.set_editor_property('description', 'SchlossteichLakebedMask')
custom.set_editor_property('code', """
// Smooth Z transition right at waterline (285..314 cm)
float zMask = 1.0 - saturate((WorldPos.z - 285.0) / (314.0 - 285.0));
// Soft XY bounds around Schlossteich WaterVolume (X: -17000..44000, Y: -13000..39000)
float xIn = saturate((WorldPos.x - (-17500.0)) / 1000.0) * saturate((44500.0 - WorldPos.x) / 1000.0);
float yIn = saturate((WorldPos.y - (-13500.0)) / 1000.0) * saturate((39500.0 - WorldPos.y) / 1000.0);
return zMask * xIn * yIn;
""")

inp = unreal.CustomInput()
inp.set_editor_property('input_name', 'WorldPos')
custom.set_editor_property('inputs', [inp])
mel.connect_material_expressions(wp, '', custom, 'WorldPos')

# Dark brown lakebed color parameter (rich dark muddy/earthy brown)
lakebed_col = add_expr(unreal.MaterialExpressionVectorParameter, 1500, 350)
lakebed_col.set_editor_property('parameter_name', 'LakebedColor')
lakebed_col.set_editor_property('default_value', unreal.LinearColor(0.032, 0.017, 0.008, 1.0))

# Subtle organic luminance variation from original grass luminance (0.75..1.25) so lakebed looks natural, not flat
desat = add_expr(unreal.MaterialExpressionDesaturation, 1500, 200)
mel.connect_material_expressions(orig_bc_node, orig_bc_out, desat, '')

var_custom = add_expr(unreal.MaterialExpressionCustom, 1750, 300)
var_custom.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
var_custom.set_editor_property('description', 'OrganicLakebedTint')
var_custom.set_editor_property('code', """
float lum = saturate(Gray.r);
float organic = lerp(0.70, 1.35, lum);
return BaseBrown.rgb * organic;
""")
ci1 = unreal.CustomInput()
ci1.set_editor_property('input_name', 'BaseBrown')
ci2 = unreal.CustomInput()
ci2.set_editor_property('input_name', 'Gray')
var_custom.set_editor_property('inputs', [ci1, ci2])
mel.connect_material_expressions(lakebed_col, '', var_custom, 'BaseBrown')
mel.connect_material_expressions(desat, '', var_custom, 'Gray')

# Lerp BaseColor: Grass -> Dark Brown Lakebed
lerp_bc = add_expr(unreal.MaterialExpressionLinearInterpolate, 2050, 250)
mel.connect_material_expressions(orig_bc_node, orig_bc_out, lerp_bc, 'A')
mel.connect_material_expressions(var_custom, '', lerp_bc, 'B')
mel.connect_material_expressions(custom, '', lerp_bc, 'Alpha')
mel.connect_material_property(lerp_bc, '', unreal.MaterialProperty.MP_BASE_COLOR)

# Lerp Roughness: Grass -> 0.85 (matte/wet muddy bed)
bed_rough = add_expr(unreal.MaterialExpressionScalarParameter, 1750, 500)
bed_rough.set_editor_property('parameter_name', 'LakebedRoughness')
bed_rough.set_editor_property('default_value', 0.85)

lerp_rg = add_expr(unreal.MaterialExpressionLinearInterpolate, 2050, 480)
mel.connect_material_expressions(orig_rg_node, orig_rg_out, lerp_rg, 'A')
mel.connect_material_expressions(bed_rough, '', lerp_rg, 'B')
mel.connect_material_expressions(custom, '', lerp_rg, 'Alpha')
mel.connect_material_property(lerp_rg, '', unreal.MaterialProperty.MP_ROUGHNESS)

mel.recompile_material(m)
eal.save_asset(dst_mat_path, only_if_is_dirty=False)
print("BUILT_AND_SAVED:", dst_mat_path, "two_sided=", m.get_editor_property('two_sided'))

# Create MI_GTA_Landscape_Grass_Seeboden copying overrides from MI_GTA_Landscape_Grass
if eal.does_asset_exist(dst_mi_path):
    mi = unreal.load_asset(dst_mi_path)
else:
    factory = unreal.MaterialInstanceConstantFactoryNew()
    mi = at.create_asset('MI_GTA_Landscape_Grass_Seeboden', target_dir, unreal.MaterialInstanceConstant, factory)

mel.set_material_instance_parent(mi, m)
src_mi = unreal.load_asset(src_mi_path)
if src_mi:
    for sp in src_mi.get_editor_property('scalar_parameter_values'):
        pname = sp.get_editor_property('parameter_info').get_editor_property('name')
        pval  = sp.get_editor_property('parameter_value')
        mel.set_material_instance_scalar_parameter_value(mi, pname, pval)
    for vp in src_mi.get_editor_property('vector_parameter_values'):
        pname = vp.get_editor_property('parameter_info').get_editor_property('name')
        pval  = vp.get_editor_property('parameter_value')
        mel.set_material_instance_vector_parameter_value(mi, pname, pval)

mel.set_material_instance_vector_parameter_value(mi, 'LakebedColor', unreal.LinearColor(0.030, 0.016, 0.007, 1.0))
mel.set_material_instance_scalar_parameter_value(mi, 'LakebedRoughness', 0.85)
mel.update_material_instance(mi)
eal.save_asset(dst_mi_path, only_if_is_dirty=False)
print("SAVED_MI:", dst_mi_path)

# Assign to SC_Landscape_Schlossberg
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'SC_Landscape_Schlossberg':
        a.set_editor_property('landscape_material', mi)
        # Force landscape material refresh
        if hasattr(a, 'post_edit_change'):
            a.post_edit_change()
        print("ASSIGNED_TO_LANDSCAPE:", a.get_actor_label(), "->", mi.get_path_name())

# Bonus: smooth out distant wave tiling in MI_FabWater_Lake_Schlossteich & let dark brown lakebed show naturally!
lake_mi_path = '/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich'
lake_mi = unreal.load_asset(lake_mi_path)
if lake_mi:
    lake_scalars = {
        'Water Scale': 580.0,
        'Wave Speed': 0.32,
        'Variation Scale': 3200.0,
        'Variation Speed': 0.18,
        'Variation Noise': 0.45,
        'Variation Noise Speed': 0.45,
        'Variation Amount': 0.72,
        'Variation Noise Scale': 480.0,
        'BaseOpacity': 0.80,
        'Water Depth': 220.0,
        'Shore Depth': 40.0,
        'Minimum Shore Opacity': 0.15,
        'Depth Power': 0.60,
        'Main Roughness': 0.03,
        'Variant Roughness': 0.06,
        'Reflection Multiply': 2.0,
    }
    for k, v in lake_scalars.items():
        mel.set_material_instance_scalar_parameter_value(lake_mi, k, float(v))
    mel.update_material_instance(lake_mi)
    eal.save_asset(lake_mi_path, only_if_is_dirty=False)
    print("SMOOTHED_LAKE_WATER_MI_OK")

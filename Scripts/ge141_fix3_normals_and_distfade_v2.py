import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

# 1. Recompute normals & tangents on SM_Karte_v5_Wasser_GE143 LOD0 so the flattened Chemnitz river has 100% upward (0,0,1) normals!
DST = "/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143"
dst_sm = unreal.load_asset(DST)
assert dst_sm
bs = smes.get_lod_build_settings(dst_sm, 0)
bs.set_editor_property('recompute_normals', True)
bs.set_editor_property('recompute_tangents', True)
smes.set_lod_build_settings(dst_sm, 0, bs)
eal.save_asset(DST, only_if_is_dirty=False)
print("RECOMPUTE_NORMALS_OK")

# 2. Add Camera-Distance Fade to MP_NORMAL in M_FabWater_Refraction_GE141
#    Eliminates ALL distant tiling fan-stripes across the Schlossteich while keeping crisp waves & strong refraction up close!
m_path = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
m = unreal.load_asset(m_path)
norm_custom = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)
assert isinstance(norm_custom, unreal.MaterialExpressionCustom)

in_names = [inp.get_editor_property('input_name') for inp in norm_custom.get_editor_property('inputs')]
if 'WP' not in in_names:
    wp2 = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -500, 920)
    cam = mel.create_material_expression(m, unreal.MaterialExpressionCameraPositionWS, -500, 1020)
    in_wp = unreal.CustomInput(); in_wp.set_editor_property('input_name', 'WP')
    in_cam = unreal.CustomInput(); in_cam.set_editor_property('input_name', 'CamPos')
    old_inputs = list(norm_custom.get_editor_property('inputs'))
    old_inputs.extend([in_wp, in_cam])
    norm_custom.set_editor_property('inputs', old_inputs)
    mel.connect_material_expressions(wp2, '', norm_custom, 'WP')
    mel.connect_material_expressions(cam, '', norm_custom, 'CamPos')

norm_custom.set_editor_property(
    'code',
    'float2 r2 = float2(N2.x * 0.7986355 + N2.y * 0.6018150, -N2.x * 0.6018150 + N2.y * 0.7986355); '
    'float2 r3 = float2(N3.x * 0.6018150 - N3.y * 0.7986355,  N3.x * 0.7986355 + N3.y * 0.6018150); '
    'float dist = length(CamPos - WP); '
    'float distFade = lerp(1.0, 0.12, smoothstep(2200.0, 9500.0, dist)); '
    'float2 nonPeriodic = r2 * 0.52 + r3 * 0.48; '
    'float2 xy = lerp(N.rg, nonPeriodic, saturate(Blend)) * Strength * distFade; '
    'return normalize(float3(xy, max(N.b, 0.001)));'
)

m.set_editor_property('two_sided', False)
m.set_editor_property('refraction_method', unreal.RefractionMode.RM_PIXEL_NORMAL_OFFSET)
m.set_editor_property('refraction_depth_bias', 0.0)
mel.recompile_material(m)
eal.save_asset(m_path, only_if_is_dirty=False)
print("MASTER_DISTFADE_COMPILED_OK")

# 3. Boost visible underwater distortion on Lake & River MIs
lake_mi_path = '/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich'
lake_mi = unreal.load_asset(lake_mi_path)
for k, v in {
    'BaseOpacity': 0.84,
    'Minimum Shore Opacity': 0.22,
    'Shore Depth': 65.0,
    'Main Roughness': 0.048,
    'Variant Roughness': 0.052,
    'RefractionIOR': 1.85,
    'RefractionFadeDistance': 10.0,
    'NormalStrength': 2.35,
    'AntiTileBlend': 1.0,
}.items():
    mel.set_material_instance_scalar_parameter_value(lake_mi, k, float(v))
mel.update_material_instance(lake_mi)
eal.save_asset(lake_mi_path, only_if_is_dirty=False)

river_mi_path = '/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz'
river_mi = unreal.load_asset(river_mi_path)
for k, v in {
    'BaseOpacity': 0.83,
    'Minimum Shore Opacity': 0.24,
    'Shore Depth': 55.0,
    'Main Roughness': 0.048,
    'Variant Roughness': 0.055,
    'RefractionIOR': 1.95,
    'RefractionFadeDistance': 8.0,
    'NormalStrength': 2.45,
    'AntiTileBlend': 0.95,
}.items():
    mel.set_material_instance_scalar_parameter_value(river_mi, k, float(v))
mel.update_material_instance(river_mi)
eal.save_asset(river_mi_path, only_if_is_dirty=False)

unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("ALL_SAVED_V2_OK")

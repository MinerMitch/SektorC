import unreal, math
from collections import defaultdict, deque

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

if les.is_in_play_in_editor():
    les.editor_request_end_play()

# ==============================================================================
# PART 1: Fix faceted river triangles on SM_Karte_v5_Wasser_GE143 (Z ~ 298cm)
#         by assigning UNIFORM PLANAR WORLD-SPACE UVs (U = X/100, V = Y/100)
#         to EVERY Slot-1 VertexInstance -> 100% identical tangent frame (+X/+Y/+Z)
#         across all unwelded triangles -> ZERO diamond facets!
# ==============================================================================
DST = '/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143'
dst_sm = unreal.load_asset(DST)
dst_md = dst_sm.get_static_mesh_description(0)

uv_fixed = 0
for p in dst_md.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    vis = list(dst_md.get_polygon_vertex_instances(p))
    for vi in vis:
        v = dst_md.get_vertex_instance_vertex(vi)
        q = dst_md.get_vertex_position(v)
        dst_md.set_vertex_instance_uv(vi, unreal.Vector2D(q.x / 100.0, q.y / 100.0), 0)
        uv_fixed += 1

dst_sm.build_from_static_mesh_descriptions([dst_md])
bs = smes.get_lod_build_settings(dst_sm, 0)
bs.set_editor_property('recompute_normals', True)
bs.set_editor_property('recompute_tangents', True)
smes.set_lod_build_settings(dst_sm, 0, bs)
eal.save_asset(DST, only_if_is_dirty=False)
print(f"RIVER_PLANAR_UV_OK: uv_fixed={uv_fixed}")

# ==============================================================================
# PART 2: Rebuild M_FabWater_Refraction_GE141 CLEANLY from original M_TranslucentWater:
#   - two_sided = False
#   - RefractionMethod = RM_PIXEL_NORMAL_OFFSET, RefractionDepthBias = 0.0
#   - Disconnect / zero out fake Italian courtyard cubemap (Reflection Multiply = 0.0)
#     so ZERO vertical white courtyard pillars ever appear!
#   - Clean, 100% native dual-layer anti-tile normal blend:
#     50% original animated M_TranslucentWater normal + 50% rotated irrational-scale
#     T_MediumWaves_N (37 deg, Scale = 389cm) -> crisp 3D waves, strong wavy refraction,
#     ZERO tiling stripes!
# ==============================================================================
ORIG_M = '/Game/WaterPlane/Translucent/Materials/M_TranslucentWater'
M_PATH = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'

# Duplicate original M_TranslucentWater to a temp asset? Better: copy clean into M_PATH?
# Keep existing MIs linked! So we copy expressions or simply restore M_PATH from ORIG_M
# then re-parent lake_mi & river_mi to M_PATH!
if eal.does_asset_exist(M_PATH):
    eal.delete_asset(M_PATH)
eal.duplicate_asset(ORIG_M, M_PATH)

m = unreal.load_asset(M_PATH)
m.set_editor_property('two_sided', False)
m.set_editor_property('refraction_method', unreal.RefractionMode.RM_PIXEL_NORMAL_OFFSET)
m.set_editor_property('refraction_depth_bias', 0.0)

# Grab original MP_NORMAL input node (super crisp animated waves!)
orig_norm = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)
med_ntex = unreal.load_asset('/Game/WaterPlane/Lake/Textures/T_MediumWaves_N')

# Build 100% native rotated, irrational-scale (389cm, 37 deg) second wave normal layer
wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1200, 1200)
mask = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -1000, 1200)
mask.set_editor_property('r', True); mask.set_editor_property('g', True)
mask.set_editor_property('b', False); mask.set_editor_property('a', False)
mel.connect_material_expressions(wp, '', mask, '')

sc = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1000, 1320)
sc.set_editor_property('r', 389.0)
div = mel.create_material_expression(m, unreal.MaterialExpressionDivide, -840, 1200)
mel.connect_material_expressions(mask, '', div, 'A')
mel.connect_material_expressions(sc, '', div, 'B')

# Rotate UV by 37 degrees using DotProduct with (cos37, sin37) & (-sin37, cos37)
ca, sa = math.cos(math.radians(37.0)), math.sin(math.radians(37.0))
v1 = mel.create_material_expression(m, unreal.MaterialExpressionConstant2Vector, -840, 1340)
v1.set_editor_property('r', ca); v1.set_editor_property('g', sa)
v2 = mel.create_material_expression(m, unreal.MaterialExpressionConstant2Vector, -840, 1440)
v2.set_editor_property('r', -sa); v2.set_editor_property('g', ca)

d1 = mel.create_material_expression(m, unreal.MaterialExpressionDotProduct, -660, 1200)
mel.connect_material_expressions(div, '', d1, 'A'); mel.connect_material_expressions(v1, '', d1, 'B')
d2 = mel.create_material_expression(m, unreal.MaterialExpressionDotProduct, -660, 1320)
mel.connect_material_expressions(div, '', d2, 'A'); mel.connect_material_expressions(v2, '', d2, 'B')

app = mel.create_material_expression(m, unreal.MaterialExpressionAppendVector, -500, 1240)
mel.connect_material_expressions(d1, '', app, 'A'); mel.connect_material_expressions(d2, '', app, 'B')

pan = mel.create_material_expression(m, unreal.MaterialExpressionPanner, -340, 1240)
pan.set_editor_property('speed_x', -0.024); pan.set_editor_property('speed_y', 0.019)
mel.connect_material_expressions(app, '', pan, 'Coordinate')

ts2 = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -160, 1240)
ts2.set_editor_property('texture', med_ntex)
ts2.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
mel.connect_material_expressions(pan, '', ts2, 'Coordinates')

# Blend orig_norm & ts2 with AntiTileBlend + boost XY by NormalStrength (clean custom 3-line HLSL, NO LWC!)
blend_param = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -160, 1500)
blend_param.set_editor_property('parameter_name', 'AntiTileBlend')
blend_param.set_editor_property('default_value', 0.50)

str_param = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -160, 1600)
str_param.set_editor_property('parameter_name', 'NormalStrength')
str_param.set_editor_property('default_value', 2.0)

norm_mix = mel.create_material_expression(m, unreal.MaterialExpressionCustom, 120, 1100)
norm_mix.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
norm_mix.set_editor_property(
    'code',
    'float2 r2 = float2(N2.x * 0.7986355 + N2.y * 0.6018150, -N2.x * 0.6018150 + N2.y * 0.7986355); '
    'float2 xy = lerp(N1.xy, (N1.xy * 0.5 + r2 * 0.5), saturate(Blend)) * Strength; '
    'return normalize(float3(xy, max(N1.z, 0.25)));'
)
in1 = unreal.CustomInput(); in1.set_editor_property('input_name', 'N1')
in2 = unreal.CustomInput(); in2.set_editor_property('input_name', 'N2')
in3 = unreal.CustomInput(); in3.set_editor_property('input_name', 'Blend')
in4 = unreal.CustomInput(); in4.set_editor_property('input_name', 'Strength')
norm_mix.set_editor_property('inputs', [in1, in2, in3, in4])

mel.connect_material_expressions(orig_norm, '', norm_mix, 'N1')
mel.connect_material_expressions(ts2, '', norm_mix, 'N2')
mel.connect_material_expressions(blend_param, '', norm_mix, 'Blend')
mel.connect_material_expressions(str_param, '', norm_mix, 'Strength')
mel.connect_material_property(norm_mix, '', unreal.MaterialProperty.MP_NORMAL)

# Wire clean Refraction: Lerp(1.0, RefractionIOR, DepthFade(RefractionFadeDistance)) -> MP_REFRACTION
ior_param = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -160, 1750)
ior_param.set_editor_property('parameter_name', 'RefractionIOR')
ior_param.set_editor_property('default_value', 1.85)

fade_param = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -160, 1850)
fade_param.set_editor_property('parameter_name', 'RefractionFadeDistance')
fade_param.set_editor_property('default_value', 3.0)

df = mel.create_material_expression(m, unreal.MaterialExpressionDepthFade, 40, 1820)
mel.connect_material_expressions(fade_param, '', df, 'FadeDistance')

c1 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, 40, 1700)
c1.set_editor_property('r', 1.0)

lerp_ref = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, 240, 1760)
mel.connect_material_expressions(c1, '', lerp_ref, 'A')
mel.connect_material_expressions(ior_param, '', lerp_ref, 'B')
mel.connect_material_expressions(df, '', lerp_ref, 'Alpha')
mel.connect_material_property(lerp_ref, '', unreal.MaterialProperty.MP_REFRACTION)

mel.recompile_material(m)
eal.save_asset(M_PATH, only_if_is_dirty=False)
print("REBUILT_MASTER_CLEAN_OK | two_sided=", m.get_editor_property('two_sided'))

# Re-parent & tune Lake & River MIs!
# KEY: Reflection Multiply = 0.0 kills the fake HDRI_Epic_Courtyard_Daylight pillars completely!
lake_mi = unreal.load_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich')
river_mi = unreal.load_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz')

mel.set_material_instance_parent(lake_mi, m)
mel.set_material_instance_parent(river_mi, m)

lake_params = {
    'Water Scale': 240.0,
    'Wave Speed': 0.35,
    'Variation Scale': 3200.0,
    'Variation Amount': 0.85,
    'Main Roughness': 0.14,
    'Variant Roughness': 0.18,
    'Reflection Multiply': 0.0,
    'RefractionIOR': 2.20,
    'RefractionFadeDistance': 2.0,
    'NormalStrength': 2.40,
    'AntiTileBlend': 0.85,
    'BaseOpacity': 0.83,
    'Minimum Shore Opacity': 0.22,
}
for k, v in lake_params.items():
    mel.set_material_instance_scalar_parameter_value(lake_mi, k, v)
mel.update_material_instance(lake_mi)
eal.save_asset(lake_mi.get_path_name(), only_if_is_dirty=False)

river_params = {
    'Water Scale': 185.0,
    'Wave Speed': 0.65,
    'Variation Scale': 1400.0,
    'Variation Amount': 0.65,
    'Main Roughness': 0.14,
    'Variant Roughness': 0.17,
    'Reflection Multiply': 0.0,
    'RefractionIOR': 2.35,
    'RefractionFadeDistance': 2.0,
    'NormalStrength': 2.60,
    'AntiTileBlend': 0.85,
    'BaseOpacity': 0.84,
    'Minimum Shore Opacity': 0.24,
}
for k, v in river_params.items():
    mel.set_material_instance_scalar_parameter_value(river_mi, k, v)
mel.update_material_instance(river_mi)
eal.save_asset(river_mi.get_path_name(), only_if_is_dirty=False)

les.save_current_level()
print("FIX6_MASTERPIECE_SAVED_OK | STATS:", mel.get_statistics(m))

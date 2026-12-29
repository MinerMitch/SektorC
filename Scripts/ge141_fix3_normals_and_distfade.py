import unreal, math
from collections import defaultdict

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

# ============================================================================
# 1. SET FLAT UPWARD VERTEX NORMALS (0, 0, 1) ON CHEMNITZ RIVER (SLOT 1)
#    This removes the bright tilted triangle reflections at the river bank!
#    Slot 0 (Schlossteich) remains 100% untouched.
# ============================================================================
DST = "/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143"
dst_sm = unreal.load_asset(DST)
assert dst_sm
md = dst_sm.get_static_mesh_description(0)

# Find Chemnitz component polygons
parent = {}
pos = {}
poly_list = []
for p in md.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    ids = []
    for v in md.get_polygon_vertices(p):
        vid = v.id_value
        if vid not in parent:
            parent[vid] = vid
            pos[vid] = md.get_vertex_position(v)
        ids.append(vid)
    poly_list.append((p, ids))
    for i in range(1, len(ids)):
        ra, rb = ids[0], ids[i]
        while parent[ra] != ra: ra = parent[ra]
        while parent[rb] != rb: rb = parent[rb]
        if ra != rb: parent[rb] = ra

comps = defaultdict(list)
for vid in parent:
    r = vid
    while parent[r] != r: r = parent[r]
    comps[r].append(vid)
chemnitz_set = set(min(
    comps.values(),
    key=lambda ids: min(math.hypot(pos[i].x - 27858, pos[i].y + 3227) for i in ids)
))

up = unreal.Vector(0.0, 0.0, 1.0)
tan = unreal.Vector(1.0, 0.0, 0.0)
fixed_vi = 0
for p, ids in poly_list:
    if not ids or ids[0] not in chemnitz_set:
        continue
    for vi in md.get_polygon_vertex_instances(p):
        md.set_vertex_instance_normal(vi, up)
        md.set_vertex_instance_tangent(vi, tan)
        fixed_vi += 1

dst_sm.build_from_static_mesh_descriptions([md])
eal.save_asset(DST, only_if_is_dirty=False)
print(f"CHEMNITZ_UP_NORMALS_FIXED={fixed_vi}")

# ============================================================================
# 2. ADD CAMERA-DISTANCE FADE TO MP_NORMAL IN M_FabWater_Refraction_GE141
#    Eliminates ALL distant tiling fan-stripes across the Schlossteich
#    while keeping crisp strong waves & boosted underwater distortion up close!
# ============================================================================
m_path = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
m = unreal.load_asset(m_path)
norm_custom = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)
assert isinstance(norm_custom, unreal.MaterialExpressionCustom)

# Check existing input names on norm_custom
in_names = [inp.get_editor_property('input_name') for inp in norm_custom.get_editor_property('inputs')]
print("NORM_CUSTOM_INPUTS_BEFORE=", in_names)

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

# Smoothly fade wave normal amplitude with camera distance (25m -> 110m) so distant reflections are 100% stripe-free!
norm_custom.set_editor_property(
    'code',
    'float2 r2 = float2(N2.x * 0.7986355 + N2.y * 0.6018150, -N2.x * 0.6018150 + N2.y * 0.7986355); '
    'float2 r3 = float2(N3.x * 0.6018150 - N3.y * 0.7986355,  N3.x * 0.7986355 + N3.y * 0.6018150); '
    'float dist = length(CamPos - WP); '
    'float distFade = lerp(1.0, 0.16, smoothstep(2500.0, 11000.0, dist)); '
    'float2 nonPeriodic = r2 * 0.52 + r3 * 0.48; '
    'float2 xy = lerp(N.rg, nonPeriodic, saturate(Blend)) * Strength * distFade; '
    'return normalize(float3(xy, max(N.b, 0.001)));'
)

m.set_editor_property('two_sided', False)
m.set_editor_property('refraction_method', unreal.RefractionMode.RM_PIXEL_NORMAL_OFFSET)
m.set_editor_property('refraction_depth_bias', 0.0)
mel.recompile_material(m)
eal.save_asset(m_path, only_if_is_dirty=False)

# Boost refraction clearly (1.85 Lake / 1.95 River) while keeping rich water body (BaseOpacity 0.84 / 0.83)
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
print("NORMALS_AND_DISTFADE_SAVED")

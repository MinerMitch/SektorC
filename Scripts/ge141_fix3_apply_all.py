import unreal, math
from collections import defaultdict

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

SRC = "/Game/SektorC/Environment/SM_Karte_v5_Wasser"
DST = "/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143"

src_sm = unreal.load_asset(SRC)
dst_sm = unreal.load_asset(DST)
assert src_sm and dst_sm

src_md = src_sm.get_static_mesh_description(0)
dst_md = dst_sm.get_static_mesh_description(0)

g0_before = []
for p in dst_md.get_polygon_group_polygons(unreal.PolygonGroupID(0)):
    for v in dst_md.get_polygon_vertices(p):
        g0_before.append(round(dst_md.get_vertex_position(v).z, 3))

parent = {}
def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[rb] = ra

src_pos = {}
for p in src_md.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    ids = []
    for v in src_md.get_polygon_vertices(p):
        vid = v.id_value
        if vid not in parent:
            parent[vid] = vid
            src_pos[vid] = src_md.get_vertex_position(v)
        ids.append(vid)
    for i in range(1, len(ids)):
        union(ids[0], ids[i])

comps = defaultdict(list)
for vid in parent:
    comps[find(vid)].append(vid)
chemnitz_ids = min(
    comps.values(),
    key=lambda ids: min(math.hypot(src_pos[i].x - 27858, src_pos[i].y + 3227) for i in ids)
)
print(f"CHEMNITZ_COMPONENT_VERTS={len(chemnitz_ids)}")

# 20th-percentile Z within R=700cm -> captures flat river centerline, ignores all raised bank edges!
R2 = 700.0 * 700.0
base_z = {}
for vid in chemnitz_ids:
    q = src_pos[vid]
    local_zs = [src_pos[oid].z for oid in chemnitz_ids if (q.x - src_pos[oid].x)**2 + (q.y - src_pos[oid].y)**2 <= R2]
    local_zs.sort()
    base_z[vid] = local_zs[max(0, int(len(local_zs) * 0.20))]

# 10 rounds of spatial Gaussian smoothing (R=650cm) -> 100% horizontal cross-sections, gentle longitudinal slope!
cur_z = dict(base_z)
S2 = 650.0 * 650.0
spat_nbrs = {}
for vid in chemnitz_ids:
    q = src_pos[vid]
    nbrs = []
    for oid in chemnitz_ids:
        oq = src_pos[oid]
        d2 = (q.x - oq.x)**2 + (q.y - oq.y)**2
        if d2 <= S2:
            nbrs.append((oid, math.exp(-d2 / (2.0 * 300.0 * 300.0))))
    spat_nbrs[vid] = nbrs

for _ in range(10):
    nxt_z = {}
    for vid in chemnitz_ids:
        num = sum(w * cur_z[oid] for oid, w in spat_nbrs[vid])
        den = sum(w for _, w in spat_nbrs[vid])
        nxt_z[vid] = num / den if den > 0 else cur_z[vid]
    cur_z = nxt_z

DZ = 170.0
for vid in chemnitz_ids:
    q = src_pos[vid]
    dst_md.set_vertex_position(unreal.VertexID(vid), unreal.Vector(q.x, q.y, cur_z[vid] + DZ))

dst_sm.build_from_static_mesh_descriptions([dst_md])
eal.save_asset(DST, only_if_is_dirty=False)

dst_md2 = dst_sm.get_static_mesh_description(0)
g0_after = []
for p in dst_md2.get_polygon_group_polygons(unreal.PolygonGroupID(0)):
    for v in dst_md2.get_polygon_vertices(p):
        g0_after.append(round(dst_md2.get_vertex_position(v).z, 3))
print(f"SLOT0_UNTOUCHED={g0_before == g0_after}")

bridge_zs = []
for vid in chemnitz_ids:
    q = dst_md2.get_vertex_position(unreal.VertexID(vid))
    if 27650 <= q.x <= 28450 and -3700 <= q.y <= -2900:
        bridge_zs.append(q.z)
print(f"BRIDGE_AREA_Z: count={len(bridge_zs)} min={min(bridge_zs):.2f} max={max(bridge_zs):.2f} spread={max(bridge_zs)-min(bridge_zs):.2f}cm")

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lake_mi_path = '/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich'
river_mi_path = '/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz'
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'SM_Karte_v5_Wasser':
        c = a.static_mesh_component
        c.set_static_mesh(dst_sm)
        c.set_material(0, unreal.load_asset(lake_mi_path))
        c.set_material(1, unreal.load_asset(river_mi_path))
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)

# 2. Wire rotated anti-tiling normal layers into M_FabWater_Refraction_GE141
m_path = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
m = unreal.load_asset(m_path)
assert m

norm_custom = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)
assert isinstance(norm_custom, unreal.MaterialExpressionCustom)

tex_obj = unreal.load_asset('/Game/WaterPlane/Translucent/Textures/T_Water_N')
if not tex_obj:
    tex_obj = mel.get_material_instance_texture_parameter_value(unreal.load_asset(lake_mi_path), 'Primary Water Normal')
print("ANTI_TILE_NORMAL_TEX=", tex_obj.get_path_name() if tex_obj else None)

existing_params = set(mel.get_scalar_parameter_names(m))
if 'AntiTileBlend' not in existing_params and tex_obj is not None:
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -900, 400)
    time_node = mel.create_material_expression(m, unreal.MaterialExpressionTime, -900, 560)
    scale_p = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, 680)
    scale_p.set_editor_property('parameter_name', 'Water Scale')
    scale_p.set_editor_property('default_value', 460.0)
    speed_p = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, 780)
    speed_p.set_editor_property('parameter_name', 'Wave Speed')
    speed_p.set_editor_property('default_value', 0.35)
    blend_p = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 820)
    blend_p.set_editor_property('parameter_name', 'AntiTileBlend')
    blend_p.set_editor_property('default_value', 0.65)

    uv_custom = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -650, 480)
    uv_custom.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT2)
    uv_custom.set_editor_property('description', 'RotatedAntiTileUV')
    uv_custom.set_editor_property('code', 'float2 p = WP.xy / max(Scale * 1.73205, 1.0); float c = 0.7986355; float s = 0.6018150; float2 r = float2(p.x * c - p.y * s, p.x * s + p.y * c); return r + float2(-0.07, 0.05) * (T * Speed);')
    in_wp = unreal.CustomInput(); in_wp.set_editor_property('input_name', 'WP')
    in_sc = unreal.CustomInput(); in_sc.set_editor_property('input_name', 'Scale')
    in_t  = unreal.CustomInput(); in_t.set_editor_property('input_name', 'T')
    in_sp = unreal.CustomInput(); in_sp.set_editor_property('input_name', 'Speed')
    uv_custom.set_editor_property('inputs', [in_wp, in_sc, in_t, in_sp])
    mel.connect_material_expressions(wp, '', uv_custom, 'WP')
    mel.connect_material_expressions(scale_p, '', uv_custom, 'Scale')
    mel.connect_material_expressions(time_node, '', uv_custom, 'T')
    mel.connect_material_expressions(speed_p, '', uv_custom, 'Speed')

    uv_custom2 = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -650, 660)
    uv_custom2.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT2)
    uv_custom2.set_editor_property('description', 'RotatedAntiTileUV2')
    uv_custom2.set_editor_property('code', 'float2 p = WP.xy / max(Scale * 2.41421, 1.0); float c = 0.6018150; float s = -0.7986355; float2 r = float2(p.x * c - p.y * s, p.x * s + p.y * c); return r + float2(0.04, -0.06) * (T * Speed);')
    uv_custom2.set_editor_property('inputs', [in_wp, in_sc, in_t, in_sp])
    mel.connect_material_expressions(wp, '', uv_custom2, 'WP')
    mel.connect_material_expressions(scale_p, '', uv_custom2, 'Scale')
    mel.connect_material_expressions(time_node, '', uv_custom2, 'T')
    mel.connect_material_expressions(speed_p, '', uv_custom2, 'Speed')

    tex_s1 = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -420, 480)
    tex_s1.set_editor_property('texture', tex_obj)
    tex_s1.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_expressions(uv_custom, '', tex_s1, 'UVs')

    tex_s2 = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -420, 660)
    tex_s2.set_editor_property('texture', tex_obj)
    tex_s2.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_expressions(uv_custom2, '', tex_s2, 'UVs')

    in_n2 = unreal.CustomInput(); in_n2.set_editor_property('input_name', 'N2')
    in_n3 = unreal.CustomInput(); in_n3.set_editor_property('input_name', 'N3')
    in_bl = unreal.CustomInput(); in_bl.set_editor_property('input_name', 'Blend')
    old_inputs = list(norm_custom.get_editor_property('inputs'))
    old_inputs.extend([in_n2, in_n3, in_bl])
    norm_custom.set_editor_property('inputs', old_inputs)
    norm_custom.set_editor_property('code', 'float2 r2 = float2(N2.x * 0.7986355 + N2.y * 0.6018150, -N2.x * 0.6018150 + N2.y * 0.7986355); float2 r3 = float2(N3.x * 0.6018150 - N3.y * 0.7986355, N3.x * 0.7986355 + N3.y * 0.6018150); float2 xy = lerp(N.rg, (N.rg * 0.45 + r2 * 0.35 + r3 * 0.30), saturate(Blend)); return normalize(float3(xy * Strength, max(N.b, 0.001)));')
    mel.connect_material_expressions(tex_s1, 'RGB', norm_custom, 'N2')
    mel.connect_material_expressions(tex_s2, 'RGB', norm_custom, 'N3')
    mel.connect_material_expressions(blend_p, '', norm_custom, 'Blend')
    print("ANTI_TILE_LAYER_WIRED")

m.set_editor_property('two_sided', False)
m.set_editor_property('refraction_method', unreal.RefractionMode.RM_PIXEL_NORMAL_OFFSET)
m.set_editor_property('refraction_depth_bias', 0.0)
mel.recompile_material(m)
eal.save_asset(m_path, only_if_is_dirty=False)

# 3. Boost visible underwater refraction on Lake & River MIs
lake_mi = unreal.load_asset(lake_mi_path)
for k, v in {
    'BaseOpacity': 0.85,
    'Water Depth': 140.0,
    'Shore Depth': 65.0,
    'Minimum Shore Opacity': 0.24,
    'RefractionIOR': 1.28,
    'RefractionFadeDistance': 4.0,
    'NormalStrength': 1.85,
    'AntiTileBlend': 0.85,
    'Variation Amount': 0.88,
    'Variation Scale': 3600.0,
}.items():
    mel.set_material_instance_scalar_parameter_value(lake_mi, k, float(v))
mel.update_material_instance(lake_mi)
eal.save_asset(lake_mi_path, only_if_is_dirty=False)

river_mi = unreal.load_asset(river_mi_path)
for k, v in {
    'BaseOpacity': 0.84,
    'Water Depth': 110.0,
    'Shore Depth': 55.0,
    'Minimum Shore Opacity': 0.26,
    'RefractionIOR': 1.32,
    'RefractionFadeDistance': 3.5,
    'NormalStrength': 1.95,
    'AntiTileBlend': 0.75,
}.items():
    mel.set_material_instance_scalar_parameter_value(river_mi, k, float(v))
mel.update_material_instance(river_mi)
eal.save_asset(river_mi_path, only_if_is_dirty=False)

unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("ALL_FIX3_APPLIED_AND_SAVED")

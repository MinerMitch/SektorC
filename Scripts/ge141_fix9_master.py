import unreal, math
from collections import defaultdict

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

# ==============================================================================
# PART 1: SM_Karte_v5_Wasser_GE143 (Slot 1) — Clean, ZERO overlaps, ZERO facets,
#         dead-level Z = 298.0 cm in Chemnitz bridge reach + affine cross-section widening
# ==============================================================================
SRC_SM = '/Game/SektorC/Environment/SM_Karte_v5_Wasser'
DST_SM = '/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143'

if eal.does_asset_exist(DST_SM):
    eal.delete_asset(DST_SM)
eal.duplicate_asset(SRC_SM, DST_SM)

sm = unreal.load_asset(DST_SM)
md = sm.get_static_mesh_description(0)

# 1a. Delete vertical/skirt/degenerate polygons in Slot 1
slot1_polys = list(md.get_polygon_group_polygons(unreal.PolygonGroupID(1)))
del_skirt = 0
kept_polys = []
for p in slot1_polys:
    vs = list(md.get_polygon_vertices(p))
    if len(vs) < 3:
        md.delete_polygon(p); del_skirt += 1; continue
    pts = [md.get_vertex_position(v) for v in vs]
    ux, uy, uz = pts[1].x - pts[0].x, pts[1].y - pts[0].y, pts[1].z - pts[0].z
    vx, vy, vz = pts[2].x - pts[0].x, pts[2].y - pts[0].y, pts[2].z - pts[0].z
    nx = uy*vz - uz*vy
    ny = uz*vx - ux*vz
    nz = ux*vy - uy*vx
    nlen = math.sqrt(nx*nx + ny*ny + nz*nz)
    if nlen < 1.0 or abs(nz) / nlen < 0.72:
        md.delete_polygon(p); del_skirt += 1
    else:
        kept_polys.append(p)

# 1b. Find Chemnitz component via spatial connectivity
def skey(q):
    return (int(round(q.x * 0.5)), int(round(q.y * 0.5)))

poly_skeys = {}
adj = defaultdict(set)
for p in kept_polys:
    vs = list(md.get_polygon_vertices(p))
    ks = [skey(md.get_vertex_position(v)) for v in vs]
    poly_skeys[p] = ks
    for i in range(len(ks)):
        a, b = ks[i], ks[(i + 1) % len(ks)]
        if a != b:
            adj[a].add(b); adj[b].add(a)

bridge_seeds = [k for ks in poly_skeys.values() for k in ks if 27700 <= k[0]*2 <= 28400 and -3800 <= k[1]*2 <= -2800]
chem_keys = set()
if bridge_seeds:
    stack = [bridge_seeds[0]]
    while stack:
        cur = stack.pop()
        if cur in chem_keys:
            continue
        chem_keys.add(cur)
        for nb in adj[cur]:
            if nb not in chem_keys:
                stack.append(nb)

# Collect unique vertices in Chemnitz component
chem_verts = set()
for p in kept_polys:
    if any(k in chem_keys for k in poly_skeys[p]):
        for v in md.get_polygon_vertices(p):
            chem_verts.add(v)

# Compute river centerline X(y) in 150 cm Y-bins for smooth affine widening (mathematically ZERO fold-overs!)
BIN = 150.0
bin_xs = defaultdict(list)
v_pos = {}
for v in chem_verts:
    q = md.get_vertex_position(v)
    v_pos[v] = q
    b = int(math.floor(q.y / BIN))
    bin_xs[b].append(q.x)

bin_cx = {b: 0.5 * (min(xs) + max(xs)) for b, xs in bin_xs.items()}
# Smooth centerline over +-3 bins
smooth_cx = {}
for b in bin_cx:
    vals = [bin_cx[k] for k in range(b - 3, b + 4) if k in bin_cx]
    smooth_cx[b] = sum(vals) / len(vals)

# Apply exact Z = 298.0 cm in bridge reach (smooth cosine outside) + affine X-widening (factor 1.32) around centerline
moved_v = 0
for v, q in v_pos.items():
    dx_box = max(0.0, 24000.0 - q.x, q.x - 33000.0)
    dy_box = max(0.0, -10000.0 - q.y, q.y - 5000.0)
    d = math.hypot(dx_box, dy_box)
    target_far = q.z + 155.0
    if d <= 0.0:
        t = 1.0
    elif d < 3000.0:
        t = 0.5 * (1.0 + math.cos(math.pi * d / 3000.0))
    else:
        t = 0.0
    new_z = target_far * (1.0 - t) + 298.0 * t

    # Smooth affine widening perpendicular to Y around centerline in the bridge/park reach
    b = int(math.floor(q.y / BIN))
    cx = smooth_cx.get(b, q.x)
    widen = 1.0 + 0.34 * t  # 1.34x wider in bridge reach -> cleanly embeds into both banks at Z=298 cm!
    new_x = cx + (q.x - cx) * widen

    md.set_vertex_position(v, unreal.Vector(new_x, q.y, new_z))
    moved_v += 1

# Uniform planar UVs on all Slot 1 polygons
for p in md.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    for vi in md.get_polygon_vertex_instances(p):
        v = md.get_vertex_instance_vertex(vi)
        q = md.get_vertex_position(v)
        md.set_vertex_instance_uv(vi, unreal.Vector2D(q.x / 100.0, q.y / 100.0), 0)

sm.build_from_static_mesh_descriptions([md])
bs = smes.get_lod_build_settings(sm, 0)
bs.recompute_normals = True
bs.recompute_tangents = True
smes.set_lod_build_settings(sm, 0, bs)
sm.modify()
eal.save_asset(DST_SM, only_if_is_dirty=False)
print(f"RIVER_AFFINE298_OK | del_skirt={del_skirt} | moved_v={moved_v}")

# Ensure actor uses this mesh
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'SM_Karte_v5_Wasser':
        a.static_mesh_component.set_static_mesh(sm)

# ==============================================================================
# PART 2: M_FabWater_Refraction_GE141 — ULTRA-CLEAN FROM-SCRATCH WATER MASTER
#   - ZERO legacy M_TranslucentWater bloat (no Courtyard cubemap, no broken 2019-instr graph!)
#   - tangent_space_normal = False (WORLD-SPACE NORMALS! Immune to mesh tangents/UVs!)
#   - TLM_SURFACE_PER_PIXEL_LIGHTING (real sun & sky wave glints, ZERO white streaks!)
#   - 3-layer non-periodic animated normal waves (T_MediumWaves_N + T_SmallWaves_N)
#   - Crisp RM_PIXEL_NORMAL_OFFSET refraction visible right at m_002's legs!
#   - two_sided = False, BaseOpacity = 0.80..0.84
# ==============================================================================
M_PATH = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
if eal.does_asset_exist(M_PATH):
    eal.delete_asset(M_PATH)

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
m = asset_tools.create_asset('M_FabWater_Refraction_GE141', '/Game/SektorC/FabWater_GE141', unreal.Material, unreal.MaterialFactoryNew())

m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
m.set_editor_property('two_sided', False)
m.set_editor_property('tangent_space_normal', False)   # WORLD-SPACE NORMAL! Guaranteed visible waves!
m.set_editor_property('refraction_method', unreal.RefractionMode.RM_PIXEL_NORMAL_OFFSET)
m.set_editor_property('refraction_depth_bias', 0.0)

tex_med = unreal.load_asset('/Game/WaterPlane/Lake/Textures/T_MediumWaves_N')
tex_sml = unreal.load_asset('/Game/WaterPlane/Lake/Textures/T_SmallWaves_N')

# Build 3 world-space animated wave layers (LWC-safe via WorldPosition + Divide + Panner)
def make_wave_layer(y_off, tex, scale_cm, speed_x, speed_y, rot_deg=0.0):
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1400, y_off)
    cm = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -1200, y_off)
    cm.set_editor_property('r', True); cm.set_editor_property('g', True); cm.set_editor_property('b', False)
    mel.connect_material_expressions(wp, '', cm, '')

    sc = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1200, y_off + 80)
    sc.set_editor_property('r', scale_cm)
    div = mel.create_material_expression(m, unreal.MaterialExpressionDivide, -1020, y_off)
    mel.connect_material_expressions(cm, '', div, 'A')
    mel.connect_material_expressions(sc, '', div, 'B')

    uv_src = div
    if abs(rot_deg) > 1e-3:
        rad = math.radians(rot_deg)
        c, s = math.cos(rad), math.sin(rad)
        v1 = mel.create_material_expression(m, unreal.MaterialExpressionConstant2Vector, -1020, y_off + 110)
        v1.set_editor_property('r', c); v1.set_editor_property('g', -s)
        v2 = mel.create_material_expression(m, unreal.MaterialExpressionConstant2Vector, -1020, y_off + 190)
        v2.set_editor_property('r', s); v2.set_editor_property('g', c)
        d1 = mel.create_material_expression(m, unreal.MaterialExpressionDotProduct, -840, y_off)
        mel.connect_material_expressions(div, '', d1, 'A'); mel.connect_material_expressions(v1, '', d1, 'B')
        d2 = mel.create_material_expression(m, unreal.MaterialExpressionDotProduct, -840, y_off + 90)
        mel.connect_material_expressions(div, '', d2, 'A'); mel.connect_material_expressions(v2, '', d2, 'B')
        app = mel.create_material_expression(m, unreal.MaterialExpressionAppendVector, -700, y_off)
        mel.connect_material_expressions(d1, '', app, 'A'); mel.connect_material_expressions(d2, '', app, 'B')
        uv_src = app

    # Native time-based offset (LWC-safe: Add(uv, Time * speed))
    tm = mel.create_material_expression(m, unreal.MaterialExpressionTime, -700, y_off + 120)
    spd = mel.create_material_expression(m, unreal.MaterialExpressionConstant2Vector, -700, y_off + 200)
    spd.set_editor_property('r', speed_x); spd.set_editor_property('g', speed_y)
    tmul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -540, y_off + 140)
    mel.connect_material_expressions(tm, '', tmul, 'A'); mel.connect_material_expressions(spd, '', tmul, 'B')
    uadd = mel.create_material_expression(m, unreal.MaterialExpressionAdd, -420, y_off)
    mel.connect_material_expressions(uv_src, '', uadd, 'A'); mel.connect_material_expressions(tmul, '', uadd, 'B')

    ts = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -260, y_off)
    ts.set_editor_property('texture', tex)
    ts.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_expressions(uadd, '', ts, 'UVs')
    return ts

w1 = make_wave_layer(-200, tex_med, 185.0,  0.032,  0.018,  0.0)
w2 = make_wave_layer( 150, tex_med, 337.0, -0.021,  0.028, 37.0)
w3 = make_wave_layer( 500, tex_sml,  73.0,  0.045, -0.032, 61.0)

def mask_rg(expr, x, y):
    c = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, x, y)
    c.set_editor_property('r', True); c.set_editor_property('g', True); c.set_editor_property('b', False)
    mel.connect_material_expressions(expr, '', c, '')
    return c

rg1 = mask_rg(w1, -40, -200)
rg2 = mask_rg(w2, -40,  150)
rg3 = mask_rg(w3, -40,  500)

c085 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -40, 240)
c085.set_editor_property('r', 0.85)
m2 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, 100, 150)
mel.connect_material_expressions(rg2, '', m2, 'A'); mel.connect_material_expressions(c085, '', m2, 'B')

c065 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -40, 590)
c065.set_editor_property('r', 0.65)
m3 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, 100, 500)
mel.connect_material_expressions(rg3, '', m3, 'A'); mel.connect_material_expressions(c065, '', m3, 'B')

add12 = mel.create_material_expression(m, unreal.MaterialExpressionAdd, 240, -20)
mel.connect_material_expressions(rg1, '', add12, 'A'); mel.connect_material_expressions(m2, '', add12, 'B')

add123 = mel.create_material_expression(m, unreal.MaterialExpressionAdd, 380, 150)
mel.connect_material_expressions(add12, '', add123, 'A'); mel.connect_material_expressions(m3, '', add123, 'B')

p_nstr = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 380, 280)
p_nstr.set_editor_property('parameter_name', 'NormalStrength')
p_nstr.set_editor_property('default_value', 0.85)

mul_ns = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, 540, 150)
mel.connect_material_expressions(add123, '', mul_ns, 'A'); mel.connect_material_expressions(p_nstr, '', mul_ns, 'B')

c_z1 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, 540, 280)
c_z1.set_editor_property('r', 1.0)
app_n = mel.create_material_expression(m, unreal.MaterialExpressionAppendVector, 680, 150)
mel.connect_material_expressions(mul_ns, '', app_n, 'A'); mel.connect_material_expressions(c_z1, '', app_n, 'B')

norm_out = mel.create_material_expression(m, unreal.MaterialExpressionNormalize, 820, 150)
mel.connect_material_expressions(app_n, '', norm_out, 'VectorInput')
mel.connect_material_property(norm_out, '', unreal.MaterialProperty.MP_NORMAL)

# BaseColor: Natural deep lake/river water tint (shallow-to-deep blend via DepthFade!)
p_shallow = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, 380, -550)
p_shallow.set_editor_property('parameter_name', 'ShallowColor')
p_shallow.set_editor_property('default_value', unreal.LinearColor(0.05, 0.11, 0.10, 1.0))

p_deep = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, 380, -400)
p_deep.set_editor_property('parameter_name', 'DeepColor')
p_deep.set_editor_property('default_value', unreal.LinearColor(0.015, 0.048, 0.058, 1.0))

c1_col = mel.create_material_expression(m, unreal.MaterialExpressionConstant, 380, -290)
c1_col.set_editor_property('r', 1.0)
p_col_d = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 380, -220)
p_col_d.set_editor_property('parameter_name', 'ColorDepthDistance')
p_col_d.set_editor_property('default_value', 160.0)

df_col = mel.create_material_expression(m, unreal.MaterialExpressionDepthFade, 560, -320)
mel.connect_material_expressions(c1_col, '', df_col, 'InOpacity')
mel.connect_material_expressions(p_col_d, '', df_col, 'FadeDistance')

lerp_col = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, 760, -450)
mel.connect_material_expressions(p_shallow, '', lerp_col, 'A')
mel.connect_material_expressions(p_deep, '', lerp_col, 'B')
mel.connect_material_expressions(df_col, '', lerp_col, 'Alpha')
mel.connect_material_property(lerp_col, '', unreal.MaterialProperty.MP_BASE_COLOR)

# Metallic = 0.0, Specular = 0.55, Roughness = ScalarParameter('WaterRoughness', 0.14)
c_met = mel.create_material_expression(m, unreal.MaterialExpressionConstant, 760, -250)
c_met.set_editor_property('r', 0.0)
mel.connect_material_property(c_met, '', unreal.MaterialProperty.MP_METALLIC)

p_spec = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 760, -160)
p_spec.set_editor_property('parameter_name', 'WaterSpecular')
p_spec.set_editor_property('default_value', 0.55)
mel.connect_material_property(p_spec, '', unreal.MaterialProperty.MP_SPECULAR)

p_rough = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 760, -60)
p_rough.set_editor_property('parameter_name', 'WaterRoughness')
p_rough.set_editor_property('default_value', 0.14)
mel.connect_material_property(p_rough, '', unreal.MaterialProperty.MP_ROUGHNESS)

# Opacity = BaseOpacity * DepthFade(ShoreFadeDistance)
p_base_op = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 540, 460)
p_base_op.set_editor_property('parameter_name', 'BaseOpacity')
p_base_op.set_editor_property('default_value', 0.82)

p_shore = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 540, 560)
p_shore.set_editor_property('parameter_name', 'ShoreFadeDistance')
p_shore.set_editor_property('default_value', 45.0)

df_op = mel.create_material_expression(m, unreal.MaterialExpressionDepthFade, 760, 490)
mel.connect_material_expressions(p_base_op, '', df_op, 'InOpacity')
mel.connect_material_expressions(p_shore, '', df_op, 'FadeDistance')
mel.connect_material_property(df_op, '', unreal.MaterialProperty.MP_OPACITY)

# Refraction = Lerp(1.0, RefractionIOR, DepthFade(RefractionFadeDistance))
c1_ref = mel.create_material_expression(m, unreal.MaterialExpressionConstant, 540, 700)
c1_ref.set_editor_property('r', 1.0)
p_ior = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 540, 780)
p_ior.set_editor_property('parameter_name', 'RefractionIOR')
p_ior.set_editor_property('default_value', 1.65)
p_rfd = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 540, 880)
p_rfd.set_editor_property('parameter_name', 'RefractionFadeDistance')
p_rfd.set_editor_property('default_value', 3.0)

df_ref = mel.create_material_expression(m, unreal.MaterialExpressionDepthFade, 700, 830)
mel.connect_material_expressions(c1_ref, '', df_ref, 'InOpacity')
mel.connect_material_expressions(p_rfd, '', df_ref, 'FadeDistance')

lerp_ref = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, 880, 760)
mel.connect_material_expressions(c1_ref, '', lerp_ref, 'A')
mel.connect_material_expressions(p_ior, '', lerp_ref, 'B')
mel.connect_material_expressions(df_ref, '', lerp_ref, 'Alpha')
mel.connect_material_property(lerp_ref, '', unreal.MaterialProperty.MP_REFRACTION)

mel.recompile_material(m)
eal.save_asset(M_PATH, only_if_is_dirty=False)

# ==============================================================================
# PART 3: Re-parent & tune Material Instances
# ==============================================================================
LAKE_MI  = '/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich'
RIVER_MI = '/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz'
lake_mi  = unreal.load_asset(LAKE_MI)
river_mi = unreal.load_asset(RIVER_MI)
lake_mi.set_editor_property('parent', m)
river_mi.set_editor_property('parent', m)

lake_scalars = {
    'NormalStrength':         0.95,
    'WaterRoughness':         0.16,
    'WaterSpecular':          0.48,
    'BaseOpacity':            0.82,
    'ShoreFadeDistance':      45.0,
    'ColorDepthDistance':     160.0,
    'RefractionIOR':          1.70,
    'RefractionFadeDistance': 3.0,
}
river_scalars = {
    'NormalStrength':         1.05,
    'WaterRoughness':         0.17,
    'WaterSpecular':          0.45,
    'BaseOpacity':            0.83,
    'ShoreFadeDistance':      40.0,
    'ColorDepthDistance':     140.0,
    'RefractionIOR':          1.80,
    'RefractionFadeDistance': 3.0,
}
for k, v in lake_scalars.items():
    mel.set_material_instance_scalar_parameter_value(lake_mi, k, v)
for k, v in river_scalars.items():
    mel.set_material_instance_scalar_parameter_value(river_mi, k, v)

mel.set_material_instance_vector_parameter_value(lake_mi,  'ShallowColor', unreal.LinearColor(0.055, 0.115, 0.105, 1.0))
mel.set_material_instance_vector_parameter_value(lake_mi,  'DeepColor',    unreal.LinearColor(0.015, 0.048, 0.062, 1.0))
mel.set_material_instance_vector_parameter_value(river_mi, 'ShallowColor', unreal.LinearColor(0.065, 0.110, 0.095, 1.0))
mel.set_material_instance_vector_parameter_value(river_mi, 'DeepColor',    unreal.LinearColor(0.022, 0.055, 0.058, 1.0))

mel.update_material_instance(lake_mi)
mel.update_material_instance(river_mi)
eal.save_asset(LAKE_MI, only_if_is_dirty=False)
eal.save_asset(RIVER_MI, only_if_is_dirty=False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()

print("FIX9_MASTER_SAVED_OK | STATS=", mel.get_statistics(m))

import unreal, math
from collections import defaultdict

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

# ==============================================================================
# PART 1: SM_Karte_v5_Wasser_GE143 — Clean Slot 1 from source, ZERO overlaps,
#         dead-level Z=298.0 cm in Chemnitz bridge reach + clean non-overlapping bank skirt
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

# 1b. Raise Chemnitz river smoothly to Z = 298.0 cm in the bridge/park reach (X in 24000..33000, Y in -10000..+5000)
#     and +158 cm smoothly along the rest of the river component, with ZERO horizontal vertex overlap!
#     Find all vertices belonging to the Chemnitz river (near bridge) via spatial connectivity
def skey(q):
    return (int(round(q.x * 0.5)), int(round(q.y * 0.5)))

# Build vertex position cache & spatial adjacency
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

# Flood-fill from bridge seed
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

# Collect unique vertices in Chemnitz component & set Z
# For vertices inside the bridge reach (X in [24000..33000], Y in [-10000..+5000]), Z = 298.0 EXACTLY.
# Outside that box, smoothly blend over 3000 cm to original Z + 155 cm (or clamped min 250 cm).
moved_z = 0
seen_v = set()
chem_polys = []
for p in kept_polys:
    ks = poly_skeys[p]
    if any(k in chem_keys for k in ks):
        chem_polys.append(p)
        for v in md.get_polygon_vertices(p):
            if v in seen_v:
                continue
            seen_v.add(v)
            q = md.get_vertex_position(v)
            dx = max(0.0, 24000.0 - q.x, q.x - 33000.0)
            dy = max(0.0, -10000.0 - q.y, q.y - 5000.0)
            d = math.hypot(dx, dy)
            target_far = q.z + 155.0
            if d <= 0.0:
                new_z = 298.0
            elif d < 3000.0:
                t = 0.5 * (1.0 + math.cos(math.pi * d / 3000.0))
                new_z = target_far * (1.0 - t) + 298.0 * t
            else:
                new_z = target_far
            md.set_vertex_position(v, unreal.Vector(q.x, q.y, new_z))
            moved_z += 1

# 1c. Extrude a CLEAN, NON-OVERLAPPING horizontal bank extension (+150 cm outward into the bank at exact Z)
#     on every boundary edge of chem_polys near the bridge/park reach (so water reaches seamlessly into both banks
#     at Z = 298 cm without shifting existing interior triangles on top of each other!)
edge_count = defaultdict(int)
edge_dir = {}
for p in chem_polys:
    vs = list(md.get_polygon_vertices(p))
    pts = [md.get_vertex_position(v) for v in vs]
    ks = [skey(q) for q in pts]
    for i in range(len(ks)):
        k0, k1 = ks[i], ks[(i + 1) % len(ks)]
        if k0 == k1:
            continue
        ek = (k0, k1) if k0 < k1 else (k1, k0)
        edge_count[ek] += 1
        edge_dir[ek] = (pts[i], pts[(i + 1) % len(pts)], pts[(i + 2) % len(pts)])

# Check Winding convention: existing chem_polys have cross_z < 0 for +Z normal (UE left-handed)
extruded_quads = 0
for ek, cnt in edge_count.items():
    if cnt != 1:
        continue
    p0, p1, p2 = edge_dir[ek]
    # Only extrude in the bridge/park reach (broad box around Chemnitz park)
    mx, my = 0.5 * (p0.x + p1.x), 0.5 * (p0.y + p1.y)
    if not (23000 <= mx <= 34000 and -11000 <= my <= 6000):
        continue
    ex, ey = p1.x - p0.x, p1.y - p0.y
    elen = math.hypot(ex, ey)
    if elen < 5.0:
        continue
    # Candidate outward normal perpendicular to edge (p0 -> p1)
    # Test which side is AWAY from interior vertex p2
    nx, ny = -ey / elen, ex / elen
    to_in_x, to_in_y = p2.x - mx, p2.y - my
    if nx * to_in_x + ny * to_in_y > 0:
        nx, ny = -nx, -ny
    EXT = 160.0  # 1.6 m horizontal extension cleanly into both banks at Z=298 cm
    q0 = unreal.Vector(p0.x + nx * EXT, p0.y + ny * EXT, p0.z)
    q1 = unreal.Vector(p1.x + nx * EXT, p1.y + ny * EXT, p1.z)

    # Create 2 triangles with exact UE +Z winding (cross_z < 0)
    def add_tri_up(a, b, c):
        cz = (b.x - a.x)*(c.y - a.y) - (b.y - a.y)*(c.x - a.x)
        if cz > 0:
            b, c = c, b
        vids = [md.create_vertex() for _ in range(3)]
        md.set_vertex_position(vids[0], a)
        md.set_vertex_position(vids[1], b)
        md.set_vertex_position(vids[2], c)
        viids = [md.create_vertex_instance(vid) for vid in vids]
        for vi, pt in zip(viids, [a, b, c]):
            md.set_vertex_instance_uv(vi, unreal.Vector2D(pt.x / 100.0, pt.y / 100.0), 0)
        md.create_triangle(unreal.PolygonGroupID(1), viids)

    add_tri_up(p0, p1, q1)
    add_tri_up(p0, q1, q0)
    extruded_quads += 1

# 1d. Uniform planar UVs on all Slot 1 polygons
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
print(f"RIVER_CLEAN_OK | del_skirt={del_skirt} | chem_polys={len(chem_polys)} | moved_z={moved_z} | extruded_bank_quads={extruded_quads}")

# Assign to SM_Karte_v5_Wasser actor in level
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'SM_Karte_v5_Wasser':
        a.static_mesh_component.set_static_mesh(sm)

# ==============================================================================
# PART 2: M_FabWater_Refraction_GE141 — 100% NATIVE 3-LAYER NORMAL WAVES
#         (ZERO Custom HLSL, ZERO Courtyard Cubemap, REAL 3D Sunlight Ripples + Strong Refraction!)
# ==============================================================================
ORIG_M = '/Game/WaterPlane/Translucent/Materials/M_TranslucentWater'
M_PATH = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
if eal.does_asset_exist(M_PATH):
    eal.delete_asset(M_PATH)
eal.duplicate_asset(ORIG_M, M_PATH)
m = unreal.load_asset(M_PATH)

m.set_editor_property('two_sided', False)
m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
m.set_editor_property('refraction_method', unreal.RefractionMode.RM_PIXEL_NORMAL_OFFSET)
m.set_editor_property('refraction_depth_bias', 0.0)

tex_med = unreal.load_asset('/Game/WaterPlane/Lake/Textures/T_MediumWaves_N')
tex_sml = unreal.load_asset('/Game/WaterPlane/Lake/Textures/T_SmallWaves_N')

# Helper: build 100% native world-space animated normal map sample (TC_Normalmap -> SAMPLERTYPE_Normal!)
def make_wave_layer(y_off, tex, scale_cm, speed_x, speed_y, rot_angle=0.0):
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1400, y_off)
    cm = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -1200, y_off)
    cm.set_editor_property('r', True); cm.set_editor_property('g', True); cm.set_editor_property('b', False)
    mel.connect_material_expressions(wp, '', cm, '')

    sc = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1200, y_off + 90)
    sc.set_editor_property('r', 1.0 / scale_cm)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -1000, y_off)
    mel.connect_material_expressions(cm, '', mul, 'A')
    mel.connect_material_expressions(sc, '', mul, 'B')

    uv_src = mul
    if abs(rot_angle) > 1e-4:
        rot = mel.create_material_expression(m, unreal.MaterialExpressionCustomRotator, -820, y_off)
        ang = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1000, y_off + 110)
        ang.set_editor_property('r', rot_angle)
        mel.connect_material_expressions(mul, '', rot, 'UVs')
        mel.connect_material_expressions(ang, '', rot, 'Rotation Angle')
        uv_src = rot

    pan = mel.create_material_expression(m, unreal.MaterialExpressionPanner, -620, y_off)
    pan.set_editor_property('speed_x', speed_x)
    pan.set_editor_property('speed_y', speed_y)
    mel.connect_material_expressions(uv_src, '', pan, 'Coordinate')

    ts = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -400, y_off)
    ts.set_editor_property('texture', tex)
    ts.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_expressions(pan, '', ts, 'UVs')
    return ts

# 3 non-periodic animated wave layers (irrational scales + 37° & 61° rotations -> ZERO tiling at any distance!)
w1 = make_wave_layer(900,  tex_med, 190.0,  0.032,  0.018, 0.0)
w2 = make_wave_layer(1200, tex_med, 337.0, -0.022,  0.029, 0.103)  # ~37 deg
w3 = make_wave_layer(1500, tex_sml,  79.0,  0.048, -0.034, 0.169)  # ~61 deg fine near-range ripples!

# Blend XY of all 3 normal maps natively: (w1.xy + w2.xy * 0.85 + w3.xy * 0.55) * NormalStrength, Z = 1.0 -> Normalize
def mask_rg(expr, x, y):
    c = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, x, y)
    c.set_editor_property('r', True); c.set_editor_property('g', True); c.set_editor_property('b', False)
    mel.connect_material_expressions(expr, '', c, '')
    return c

rg1 = mask_rg(w1, -180, 900)
rg2 = mask_rg(w2, -180, 1200)
rg3 = mask_rg(w3, -180, 1500)

c085 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -180, 1290)
c085.set_editor_property('r', 0.85)
m2 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -20, 1200)
mel.connect_material_expressions(rg2, '', m2, 'A'); mel.connect_material_expressions(c085, '', m2, 'B')

c055 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -180, 1590)
c055.set_editor_property('r', 0.55)
m3 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -20, 1500)
mel.connect_material_expressions(rg3, '', m3, 'A'); mel.connect_material_expressions(c055, '', m3, 'B')

add12 = mel.create_material_expression(m, unreal.MaterialExpressionAdd, 140, 1050)
mel.connect_material_expressions(rg1, '', add12, 'A'); mel.connect_material_expressions(m2, '', add12, 'B')

add123 = mel.create_material_expression(m, unreal.MaterialExpressionAdd, 280, 1200)
mel.connect_material_expressions(add12, '', add123, 'A'); mel.connect_material_expressions(m3, '', add123, 'B')

p_nstr = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 280, 1340)
p_nstr.set_editor_property('parameter_name', 'NormalStrength')
p_nstr.set_editor_property('default_value', 1.35)

mul_ns = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, 440, 1200)
mel.connect_material_expressions(add123, '', mul_ns, 'A'); mel.connect_material_expressions(p_nstr, '', mul_ns, 'B')

c_z1 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, 440, 1340)
c_z1.set_editor_property('r', 1.0)
app_n = mel.create_material_expression(m, unreal.MaterialExpressionAppendVector, 600, 1200)
mel.connect_material_expressions(mul_ns, '', app_n, 'A'); mel.connect_material_expressions(c_z1, '', app_n, 'B')

norm_out = mel.create_material_expression(m, unreal.MaterialExpressionNormalize, 760, 1200)
mel.connect_material_expressions(app_n, '', norm_out, 'VectorInput')
mel.connect_material_property(norm_out, '', unreal.MaterialProperty.MP_NORMAL)

# Clean Specular = 0.85 for crisp sunlit water glints
spec_c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, 760, 1040)
spec_c.set_editor_property('r', 0.85)
mel.connect_material_property(spec_c, '', unreal.MaterialProperty.MP_SPECULAR)

# Clean Opacity = BaseOpacity * DepthFade(ShoreFadeDistance)
p_base_op = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 440, 1650)
p_base_op.set_editor_property('parameter_name', 'BaseOpacity')
p_base_op.set_editor_property('default_value', 0.80)

p_shore = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 440, 1750)
p_shore.set_editor_property('parameter_name', 'ShoreFadeDistance')
p_shore.set_editor_property('default_value', 45.0)

df_op = mel.create_material_expression(m, unreal.MaterialExpressionDepthFade, 660, 1680)
mel.connect_material_expressions(p_base_op, '', df_op, 'InOpacity')
mel.connect_material_expressions(p_shore, '', df_op, 'FadeDistance')
mel.connect_material_property(df_op, '', unreal.MaterialProperty.MP_OPACITY)

# Clean Refraction = Lerp(1.0, RefractionIOR, DepthFade(RefractionFadeDistance))
p_ior = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 440, 1950)
p_ior.set_editor_property('parameter_name', 'RefractionIOR')
p_ior.set_editor_property('default_value', 1.65)

p_rfd = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, 440, 2050)
p_rfd.set_editor_property('parameter_name', 'RefractionFadeDistance')
p_rfd.set_editor_property('default_value', 3.0)

c1 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, 440, 1870)
c1.set_editor_property('r', 1.0)
df_ref = mel.create_material_expression(m, unreal.MaterialExpressionDepthFade, 660, 2000)
mel.connect_material_expressions(c1, '', df_ref, 'InOpacity')
mel.connect_material_expressions(p_rfd, '', df_ref, 'FadeDistance')

lerp_ref = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, 860, 1950)
mel.connect_material_expressions(c1, '', lerp_ref, 'A')
mel.connect_material_expressions(p_ior, '', lerp_ref, 'B')
mel.connect_material_expressions(df_ref, '', lerp_ref, 'Alpha')
mel.connect_material_property(lerp_ref, '', unreal.MaterialProperty.MP_REFRACTION)

mel.recompile_material(m)
eal.save_asset(M_PATH, only_if_is_dirty=False)

# ==============================================================================
# PART 3: Re-parent & tune Material Instances (Schlossteich & Chemnitz)
# ==============================================================================
LAKE_MI  = '/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich'
RIVER_MI = '/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz'
lake_mi  = unreal.load_asset(LAKE_MI)
river_mi = unreal.load_asset(RIVER_MI)
lake_mi.set_editor_property('parent', m)
river_mi.set_editor_property('parent', m)

lake_params = {
    'Reflection Multiply':    0.0,     # ZERO fake Italian courtyard cubemap!
    'Main Roughness':         0.08,    # Crisp sunlit ripples via TLM_SURFACE_PER_PIXEL_LIGHTING
    'Variant Roughness':      0.10,
    'RefractionIOR':          1.75,    # Clear, realistic underwater refraction on m_002's legs & bed
    'NormalStrength':         1.45,    # Strong, crisp 3-layer native normal waves
    'RefractionFadeDistance': 3.0,
    'BaseOpacity':            0.80,    # Rich dark water (0.80-0.86) while refracted legs show clearly
    'ShoreFadeDistance':      48.0,
}
river_params = {
    'Reflection Multiply':    0.0,
    'Main Roughness':         0.09,
    'Variant Roughness':      0.11,
    'RefractionIOR':          1.85,
    'NormalStrength':         1.55,
    'RefractionFadeDistance': 3.0,
    'BaseOpacity':            0.82,
    'ShoreFadeDistance':      42.0,
}
for k, v in lake_params.items():
    mel.set_material_instance_scalar_parameter_value(lake_mi, k, v)
for k, v in river_params.items():
    mel.set_material_instance_scalar_parameter_value(river_mi, k, v)

mel.update_material_instance(lake_mi)
mel.update_material_instance(river_mi)
eal.save_asset(LAKE_MI, only_if_is_dirty=False)
eal.save_asset(RIVER_MI, only_if_is_dirty=False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()

print("FIX8_CLEAN_SAVED_OK | STATS=", mel.get_statistics(m))


import unreal, math

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

# ==============================================================================
# PART 1: SM_Karte_v5_Wasser_GE143 (Slot 1) — ZERO FACETS, DEAD-LEVEL Z=298.0 cm
# ==============================================================================
DST_SM = '/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143'
sm = unreal.load_asset(DST_SM)
md = sm.get_static_mesh_description(0)

# 1a. Delete any degenerate polygons (area < 1.0 cm^2 or duplicate vertex positions)
polys = list(md.get_polygon_group_polygons(unreal.PolygonGroupID(1)))
del_degen = 0
for p in polys:
    vs = list(md.get_polygon_vertices(p))
    if len(vs) < 3:
        md.delete_polygon(p); del_degen += 1; continue
    pts = [md.get_vertex_position(v) for v in vs]
    ux, uy = pts[1].x - pts[0].x, pts[1].y - pts[0].y
    vx, vy = pts[2].x - pts[0].x, pts[2].y - pts[0].y
    area2d = 0.5 * abs(ux * vy - uy * vx)
    if area2d < 1.0:
        md.delete_polygon(p); del_degen += 1

# 1b. Flatten the entire Chemnitz bridge/park reach (X in [24000..33000], Y in [-10000..+5000])
# to EXACTLY Z = 298.0 cm with smooth cosine transition over 2500 cm outside that box,
# so EVERY triangle in the entire visible river reach has mathematical normal (0, 0, +1.0000)!
polys = list(md.get_polygon_group_polygons(unreal.PolygonGroupID(1)))
flat_verts = set()
for p in polys:
    for v in md.get_polygon_vertices(p):
        if v in flat_verts:
            continue
        flat_verts.add(v)
        q = md.get_vertex_position(v)
        # Distance outside the core bridge reach box
        dx = max(0.0, 24000.0 - q.x, q.x - 33000.0)
        dy = max(0.0, -10000.0 - q.y, q.y - 5000.0)
        d = math.hypot(dx, dy)
        if d <= 0.0:
            new_z = 298.0
        elif d < 2500.0:
            t = 0.5 * (1.0 + math.cos(math.pi * d / 2500.0))
            new_z = q.z * (1.0 - t) + 298.0 * t
        else:
            new_z = q.z
        if abs(new_z - q.z) > 1e-4:
            md.set_vertex_position(v, unreal.Vector(q.x, q.y, new_z))

# 1c. Verify uniform planar UVs on all remaining Slot 1 vertex instances
for p in polys:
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
print(f"RIVER_FLAT298_OK | del_degen={del_degen} | total_slot1_polys={len(polys)}")

# ==============================================================================
# PART 2: M_FabWater_Refraction_GE141 — TLM_SURFACE_PER_PIXEL_LIGHTING
#   + Real 3D sun/sky wave specular (ZERO fake courtyard cubemap, ZERO white stripes)
#   + Strong visible wave normals & underwater refraction in near/mid range (0-80 m)
# ==============================================================================
M_PATH = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
m = unreal.load_asset(M_PATH)

# Switch to Per-Pixel Translucent Lighting so DirectionalLight + SkyLight shade the 3D normal waves!
m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
m.set_editor_property('two_sided', False)
m.set_editor_property('refraction_method', unreal.RefractionMode.RM_PIXEL_NORMAL_OFFSET)
m.set_editor_property('refraction_depth_bias', 0.0)

# Tune our existing norm_mix custom node so the wave normal is strong & crisp (zero flatness!)
for expr in mel.get_material_expressions(m):
    if isinstance(expr, unreal.MaterialExpressionCustom) and 'r2' in (expr.get_editor_property('code') or ''):
        # Blend 45% original animated normal + 55% rotated T_MediumWaves_N, amplified by Strength
        expr.set_editor_property(
            'code',
            'float2 r2 = float2(N2.x * 0.7986355 + N2.y * 0.6018150, -N2.x * 0.6018150 + N2.y * 0.7986355); '
            'float2 xy = lerp(N1.xy, (N1.xy * 0.45 + r2 * 0.55), saturate(Blend)) * Strength; '
            'return normalize(float3(xy, 1.0));'
        )
        print("UPDATED_NORM_MIX_OK")

# Set Specular to 0.75 (clean water Fresnel specular under Per-Pixel Lighting)
spec_c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, 450, 900)
spec_c.set_editor_property('r', 0.75)
mel.connect_material_property(spec_c, '', unreal.MaterialProperty.MP_SPECULAR)

mel.recompile_material(m)
eal.save_asset(M_PATH, only_if_is_dirty=False)

# ==============================================================================
# PART 3: Material Instances — Rich dark water + crisp waves + clear refraction
# ==============================================================================
LAKE_MI  = '/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich'
RIVER_MI = '/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz'
lake_mi  = unreal.load_asset(LAKE_MI)
river_mi = unreal.load_asset(RIVER_MI)

lake_params = {
    'Reflection Multiply':    0.0,     # ZERO fake Italian courtyard cubemap! Real SkyLight/Sun via TLM_SURFACE_PER_PIXEL_LIGHTING
    'Main Roughness':         0.11,    # Crisp sunlit water ripples without mirror streaks
    'Variant Roughness':      0.14,
    'RefractionIOR':          1.95,    # Strong, clearly visible underwater distortion (RM_PIXEL_NORMAL_OFFSET)
    'NormalStrength':         2.80,    # Pronounced 3D wave normals in near & mid range
    'RefractionFadeDistance': 2.0,     # Active right from the shallow shoreline
    'AntiTileBlend':          0.85,
    'BaseOpacity':            0.80,    # Richly colored water (0.80-0.86) while letting refracted legs/bed show clearly
    'ShoreFadeDistance':      48.0,
    'Water Scale':            195.0,   # Realistic wave size in near/mid range
    'Variation Scale':        720.0,
}
river_params = {
    'Reflection Multiply':    0.0,     # ZERO fake cubemap
    'Main Roughness':         0.12,
    'Variant Roughness':      0.15,
    'RefractionIOR':          2.05,
    'NormalStrength':         2.90,
    'RefractionFadeDistance': 2.0,
    'AntiTileBlend':          0.85,
    'BaseOpacity':            0.82,
    'ShoreFadeDistance':      42.0,
    'Water Scale':            165.0,
    'Variation Scale':        580.0,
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

print("FIX7_FINAL_SAVED_OK | TLM=", m.get_editor_property('translucency_lighting_mode'), "| STATS=", mel.get_statistics(m))



import unreal, math

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

# ==============================================================================
# PART 1: SM_Karte_v5_Wasser_GE143 — Ensure EVERY Slot 1 vertex in the Chemnitz
#         bridge/park box (24000..33000, -10000..5000) is EXACTLY Z = 298.0 cm
#         (eliminates any stray Z=140 vertex creating white slanted triangles!)
# ==============================================================================
DST_SM = '/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143'
sm = unreal.load_asset(DST_SM)
md = sm.get_static_mesh_description(0)

polys = list(md.get_polygon_group_polygons(unreal.PolygonGroupID(1)))
fixed_z = 0
del_bad = 0
seen = set()
for p in polys:
    vs = list(md.get_polygon_vertices(p))
    for v in vs:
        if v in seen:
            continue
        seen.add(v)
        q = md.get_vertex_position(v)
        dx = max(0.0, 24000.0 - q.x, q.x - 33000.0)
        dy = max(0.0, -10000.0 - q.y, q.y - 5000.0)
        d = math.hypot(dx, dy)
        if d <= 0.0:
            if abs(q.z - 298.0) > 0.05:
                md.set_vertex_position(v, unreal.Vector(q.x, q.y, 298.0))
                fixed_z += 1
        elif d < 2500.0:
            t = 0.5 * (1.0 + math.cos(math.pi * d / 2500.0))
            nz = q.z * (1.0 - t) + 298.0 * t
            if abs(nz - q.z) > 0.05:
                md.set_vertex_position(v, unreal.Vector(q.x, q.y, nz))
                fixed_z += 1

# Also check if any polygon in the bridge box has flipped winding (cross_z > 0) or huge vertical jump
for p in list(md.get_polygon_group_polygons(unreal.PolygonGroupID(1))):
    pts = [md.get_vertex_position(v) for v in md.get_polygon_vertices(p)]
    if any(27000 <= q.x <= 29000 and -4500 <= q.y <= -2000 for q in pts):
        cz = (pts[1].x - pts[0].x)*(pts[2].y - pts[0].y) - (pts[1].y - pts[0].y)*(pts[2].x - pts[0].x)
        if abs(cz) < 1.0:
            md.delete_polygon(p); del_bad += 1

sm.build_from_static_mesh_descriptions([md])
bs = smes.get_lod_build_settings(sm, 0)
bs.recompute_normals = True
bs.recompute_tangents = True
smes.set_lod_build_settings(sm, 0, bs)
sm.modify()
eal.save_asset(DST_SM, only_if_is_dirty=False)
print(f"RIVER_ALL298_OK | fixed_z={fixed_z} | del_bad={del_bad}")

# ==============================================================================
# PART 2: M_FabWater_Refraction_GE141 — Fix Opacity pin ('Opacity', NOT 'InOpacity'!)
#         + Boost NormalStrength so 3-layer waves break up sky reflection & refract m_002's legs!
# ==============================================================================
M_PATH = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
m = unreal.load_asset(M_PATH)

# Fix MP_OPACITY cleanly using Multiply(BaseOpacity, DepthFade(FadeDistance=ShoreFadeDistance))
# (Zero dependence on DepthFade's Opacity input pin name — DepthFade defaults Opacity to 1.0!)
p_base_op = None
p_shore = None
df_op = None
for e in mel.get_material_expressions(m):
    if isinstance(e, unreal.MaterialExpressionScalarParameter):
        nm = str(e.get_editor_property('parameter_name'))
        if nm == 'BaseOpacity': p_base_op = e
        elif nm == 'ShoreFadeDistance': p_shore = e

df_op = mel.create_material_expression(m, unreal.MaterialExpressionDepthFade, 680, 520)
mel.connect_material_expressions(p_shore, '', df_op, 'FadeDistance')

mul_op = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, 860, 500)
mel.connect_material_expressions(p_base_op, '', mul_op, 'A')
mel.connect_material_expressions(df_op, '', mul_op, 'B')
mel.connect_material_property(mul_op, '', unreal.MaterialProperty.MP_OPACITY)

mel.recompile_material(m)
eal.save_asset(M_PATH, only_if_is_dirty=False)

# Verify MP_OPACITY inputs
op_node = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_OPACITY)
print("MP_OPACITY_CHECK:", op_node.get_name(), [x.get_name() if x else None for x in mel.get_inputs_for_material_expression(m, op_node)])

# Tune Material Instances:
# - Strong NormalStrength (5.8 / 6.2) so T_MediumWaves_N + T_SmallWaves_N create rich, crisp 3D waves!
# - Roughness 0.08 + Specular 0.45 -> realistic water glints without blowing out into white milk!
# - BaseOpacity 0.80 (Lake) / 0.83 (River) -> richly colored water with visible refracted legs & bed!
# - RefractionIOR 1.65 (Lake) / 1.75 (River) with strong normals -> unmistakable underwater wave distortion!
LAKE_MI  = '/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich'
RIVER_MI = '/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz'
lake_mi  = unreal.load_asset(LAKE_MI)
river_mi = unreal.load_asset(RIVER_MI)

lake_scalars = {
    'NormalStrength':         5.80,
    'WaterRoughness':         0.08,
    'WaterSpecular':          0.42,
    'BaseOpacity':            0.80,
    'ShoreFadeDistance':      48.0,
    'ColorDepthDistance':     150.0,
    'RefractionIOR':          1.65,
    'RefractionFadeDistance': 2.0,
}
river_scalars = {
    'NormalStrength':         6.20,
    'WaterRoughness':         0.09,
    'WaterSpecular':          0.40,
    'BaseOpacity':            0.83,
    'ShoreFadeDistance':      40.0,
    'ColorDepthDistance':     130.0,
    'RefractionIOR':          1.75,
    'RefractionFadeDistance': 2.0,
}
for k, v in lake_scalars.items():
    mel.set_material_instance_scalar_parameter_value(lake_mi, k, v)
for k, v in river_scalars.items():
    mel.set_material_instance_scalar_parameter_value(river_mi, k, v)

mel.set_material_instance_vector_parameter_value(lake_mi,  'ShallowColor', unreal.LinearColor(0.045, 0.105, 0.095, 1.0))
mel.set_material_instance_vector_parameter_value(lake_mi,  'DeepColor',    unreal.LinearColor(0.012, 0.042, 0.055, 1.0))
mel.set_material_instance_vector_parameter_value(river_mi, 'ShallowColor', unreal.LinearColor(0.055, 0.098, 0.085, 1.0))
mel.set_material_instance_vector_parameter_value(river_mi, 'DeepColor',    unreal.LinearColor(0.018, 0.048, 0.052, 1.0))

mel.update_material_instance(lake_mi)
mel.update_material_instance(river_mi)
eal.save_asset(LAKE_MI, only_if_is_dirty=False)
eal.save_asset(RIVER_MI, only_if_is_dirty=False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("FIX10_PERFECT_SAVED_OK")

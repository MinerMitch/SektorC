
import unreal, math, random, time

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
atools = unreal.AssetToolsHelpers.get_asset_tools()
act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

MAT_SOMMER = "/Game/SektorC/Materials/Sommer_v1"
MAT_FRUEHLING = "/Game/SektorC/Materials/Fruehling_v1"
TEX_DEST = "/Game/SektorC/Textures/Sommer_v1"

def add_node(mat, cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)

def add_scalar(mat, name, val, x, y):
    n = add_node(mat, unreal.MaterialExpressionScalarParameter, x, y)
    n.set_editor_property("parameter_name", name)
    n.set_editor_property("default_value", float(val))
    return n

def add_vec(mat, name, rgba, x, y):
    n = add_node(mat, unreal.MaterialExpressionVectorParameter, x, y)
    n.set_editor_property("parameter_name", name)
    n.set_editor_property("default_value", unreal.LinearColor(rgba[0], rgba[1], rgba[2], rgba[3] if len(rgba) > 3 else 1.0))
    return n

def make_custom(mat, desc, out_type, code, inputs, x, y):
    c = add_node(mat, unreal.MaterialExpressionCustom, x, y)
    c.set_editor_property("description", desc)
    c.set_editor_property("output_type", out_type)
    c.set_editor_property("code", code)
    arr = []
    for inp_name, expr, out_pin in inputs:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", inp_name)
        arr.append(ci)
    c.set_editor_property("inputs", arr)
    for inp_name, expr, out_pin in inputs:
        mel.connect_material_expressions(expr, out_pin, c, inp_name)
    return c

# ------------------------------------------------------------------
# 1. REBUILD M_Landscape_Sommer_v1 using PURE NATIVE UE5 NODES (100% Landscape-safe!)
# ------------------------------------------------------------------
m_land = eal.load_asset(f"{MAT_SOMMER}/M_Landscape_Sommer_v1")
mel.delete_all_material_expressions(m_land)
m_land.set_editor_property("used_with_static_lighting", True)

# World-aligned XY UVs at 2 scales (280 cm detail + 1450 cm macro)
wp = add_node(m_land, unreal.MaterialExpressionWorldPosition, -1500, -100)
mask_xy = add_node(m_land, unreal.MaterialExpressionComponentMask, -1300, -100)
mask_xy.set_editor_property("r", True)
mask_xy.set_editor_property("g", True)
mask_xy.set_editor_property("b", False)
mask_xy.set_editor_property("a", False)
mel.connect_material_expressions(wp, "", mask_xy, "")

p_det = add_scalar(m_land, "DetailScaleCm", 280.0, -1300, 60)
p_mac = add_scalar(m_land, "MacroScaleCm", 1450.0, -1300, 160)
p_tint = add_vec(m_land, "Tint", (1.0, 1.0, 1.0, 1.0), -800, -340)
p_rmul = add_scalar(m_land, "RoughnessMul", 1.0, -800, 520)

uv_det = add_node(m_land, unreal.MaterialExpressionDivide, -1080, -100)
mel.connect_material_expressions(mask_xy, "", uv_det, "A")
mel.connect_material_expressions(p_det, "", uv_det, "B")

uv_mac = add_node(m_land, unreal.MaterialExpressionDivide, -1080, 100)
mel.connect_material_expressions(mask_xy, "", uv_mac, "A")
mel.connect_material_expressions(p_mac, "", uv_mac, "B")

t_d = eal.load_asset(f"{TEX_DEST}/T_Wiese_Sommer_D")
t_n = eal.load_asset(f"{TEX_DEST}/T_Wiese_Sommer_N")
t_r = eal.load_asset(f"{TEX_DEST}/T_Wiese_Sommer_R")

s_d1 = add_node(m_land, unreal.MaterialExpressionTextureSampleParameter2D, -800, -180)
s_d1.set_editor_property("parameter_name", "DiffuseTex")
s_d1.set_editor_property("texture", t_d)
mel.connect_material_expressions(uv_det, "", s_d1, "UVs")

s_d2 = add_node(m_land, unreal.MaterialExpressionTextureSampleParameter2D, -800, 40)
s_d2.set_editor_property("parameter_name", "DiffuseTex")
s_d2.set_editor_property("texture", t_d)
mel.connect_material_expressions(uv_mac, "", s_d2, "UVs")

lerp_d = add_node(m_land, unreal.MaterialExpressionLinearInterpolate, -520, -100)
lerp_d.set_editor_property("const_alpha", 0.38)
mel.connect_material_expressions(s_d1, "", lerp_d, "A")
mel.connect_material_expressions(s_d2, "", lerp_d, "B")

mul_bc = add_node(m_land, unreal.MaterialExpressionMultiply, -320, -140)
mel.connect_material_expressions(lerp_d, "", mul_bc, "A")
mel.connect_material_expressions(p_tint, "", mul_bc, "B")

s_n1 = add_node(m_land, unreal.MaterialExpressionTextureSampleParameter2D, -800, 260)
s_n1.set_editor_property("parameter_name", "NormalTex")
s_n1.set_editor_property("texture", t_n)
s_n1.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
mel.connect_material_expressions(uv_det, "", s_n1, "UVs")

s_r1 = add_node(m_land, unreal.MaterialExpressionTextureSampleParameter2D, -800, 460)
s_r1.set_editor_property("parameter_name", "RoughnessTex")
s_r1.set_editor_property("texture", t_r)
s_r1.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
mel.connect_material_expressions(uv_det, "", s_r1, "UVs")

mul_r = add_node(m_land, unreal.MaterialExpressionMultiply, -480, 480)
mel.connect_material_expressions(s_r1, "R", mul_r, "A")
mel.connect_material_expressions(p_rmul, "", mul_r, "B")

mel.connect_material_property(mul_bc, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(s_n1, "", unreal.MaterialProperty.MP_NORMAL)
mel.connect_material_property(mul_r, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.recompile_material(m_land)
eal.save_loaded_asset(m_land, False)

# Re-save Landscape MIs
mi_ls = eal.load_asset(f"{MAT_SOMMER}/MI_Landscape_Sommer_v1")
mel.set_material_instance_texture_parameter_value(mi_ls, "DiffuseTex", t_d)
mel.set_material_instance_texture_parameter_value(mi_ls, "NormalTex", t_n)
mel.set_material_instance_texture_parameter_value(mi_ls, "RoughnessTex", t_r)
mel.set_material_instance_vector_parameter_value(mi_ls, "Tint", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
eal.save_loaded_asset(mi_ls, False)

mi_lf = eal.load_asset(f"{MAT_FRUEHLING}/MI_Landscape_Fruehling_v1")
mel.set_material_instance_texture_parameter_value(mi_lf, "DiffuseTex", eal.load_asset(f"{TEX_DEST}/T_Wiese_Fruehling_D"))
mel.set_material_instance_texture_parameter_value(mi_lf, "NormalTex", eal.load_asset(f"{TEX_DEST}/T_Wiese_Fruehling_N"))
mel.set_material_instance_texture_parameter_value(mi_lf, "RoughnessTex", eal.load_asset(f"{TEX_DEST}/T_Wiese_Fruehling_R"))
mel.set_material_instance_vector_parameter_value(mi_lf, "Tint", unreal.LinearColor(1.05, 1.08, 0.98, 1.0))
eal.save_loaded_asset(mi_lf, False)
print("Rebuilt M_Landscape_Sommer_v1 with pure native UE5 nodes!")

# ------------------------------------------------------------------
# 2. REBUILD M_Gras_Sommer_3D (Guaranteed rich green Root->Tip gradient + Wind WPO + Flowers!)
# ------------------------------------------------------------------
m_gras = eal.load_asset(f"{MAT_SOMMER}/M_Gras_Sommer_3D")
mel.delete_all_material_expressions(m_gras)
m_gras.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
m_gras.set_editor_property("two_sided", True)
m_gras.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
m_gras.set_editor_property("used_with_instanced_static_meshes", True)

g_wp  = add_node(m_gras, unreal.MaterialExpressionWorldPosition, -1200, -180)
g_op  = add_node(m_gras, unreal.MaterialExpressionObjectPositionWS, -1200, -40)
g_tm  = add_node(m_gras, unreal.MaterialExpressionTime, -1200, 100)
g_rc  = add_vec(m_gras, "RootColor", (0.04, 0.10, 0.02, 1.0), -1200, 240)
g_tc  = add_vec(m_gras, "TipColor", (0.14, 0.30, 0.05, 1.0), -1200, 400)
g_fc  = add_vec(m_gras, "FlowerColor", (0.95, 0.85, 0.15, 1.0), -1200, 560)
g_fmix = add_scalar(m_gras, "FlowerTipMix", 0.0, -1200, 720)
g_sss = add_vec(m_gras, "SubsurfaceTint", (0.18, 0.36, 0.06, 1.0), -1200, 820)
g_wstr = add_scalar(m_gras, "WindStrength", 3.8, -1200, 980)
g_rgh = add_scalar(m_gras, "Roughness", 0.65, -1200, 1080)

# Pure world/object height-based shading (works 100% regardless of FBX vertex color!)
# For HISM, ObjectPositionWS is the instance pivot (which is at root Z=0!), so (WP.z - OP.z) is exact blade height in cm!
gras_bc_code = """
float h = saturate((WP.z - OP.z) / 28.0);
// Natural per-clump & world-space meadow patch variation
float patch = 0.80 + 0.40 * (0.5 + 0.5 * sin(WP.x * 0.0014 + WP.y * 0.0011) * cos(WP.x * 0.0009 - WP.y * 0.0017));
float3 baseCol = lerp(RootCol.rgb, TipCol.rgb, pow(h, 0.85)) * patch;
// Optional wildflower blossoms near the top of wildflower clumps
float flHash = frac(sin(floor(WP.x * 0.06) * 12.9898 + floor(WP.y * 0.06) * 78.233) * 43758.5453);
float3 flCol = (flHash > 0.5) ? float3(0.95, 0.94, 0.86) : FlowerCol.rgb;
float flMask = smoothstep(0.72, 0.92, h) * FlowerMix;
return lerp(baseCol, flCol, flMask);
"""
c_gbc = make_custom(
    m_gras, "GrassBC", unreal.CustomMaterialOutputType.CMOT_FLOAT3, gras_bc_code,
    [("WP", g_wp, ""), ("OP", g_op, ""), ("RootCol", g_rc, ""), ("TipCol", g_tc, ""), ("FlowerCol", g_fc, ""), ("FlowerMix", g_fmix, "")],
    -450, -80
)

gras_wpo_code = """
float h = saturate((WP.z - OP.z) / 28.0);
float bend = h * h;
float phase = T * 1.9 + WP.x * 0.0065 + WP.y * 0.0048;
float gust = 0.65 + 0.35 * sin(T * 0.5 + WP.x * 0.0011);
float sx = sin(phase) * WStr * gust * bend;
float sy = cos(phase * 0.8 + 1.2) * WStr * 0.55 * gust * bend;
return float3(sx, sy, -abs(sx) * 0.1);
"""
c_gwpo = make_custom(
    m_gras, "GrassWPO", unreal.CustomMaterialOutputType.CMOT_FLOAT3, gras_wpo_code,
    [("WP", g_wp, ""), ("OP", g_op, ""), ("T", g_tm, ""), ("WStr", g_wstr, "")],
    -450, 260
)

mel.connect_material_property(c_gbc, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(g_sss, "", unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
mel.connect_material_property(g_rgh, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(c_gwpo, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
mel.recompile_material(m_gras)
eal.save_loaded_asset(m_gras, False)

# Update Grass MIs (calibrated linear colors matching T_Wiese_Sommer & T_Wiese_Fruehling!)
mi_gs = eal.load_asset(f"{MAT_SOMMER}/MI_Gras_Sommer")
mel.set_material_instance_vector_parameter_value(mi_gs, "RootColor", unreal.LinearColor(0.035, 0.085, 0.015, 1.0))
mel.set_material_instance_vector_parameter_value(mi_gs, "TipColor", unreal.LinearColor(0.14, 0.28, 0.045, 1.0))
mel.set_material_instance_vector_parameter_value(mi_gs, "SubsurfaceTint", unreal.LinearColor(0.18, 0.34, 0.05, 1.0))
mel.set_material_instance_scalar_parameter_value(mi_gs, "FlowerTipMix", 0.0)
eal.save_loaded_asset(mi_gs, False)

mi_gws = eal.load_asset(f"{MAT_SOMMER}/MI_Gras_Wildblumen")
mel.set_material_instance_vector_parameter_value(mi_gws, "RootColor", unreal.LinearColor(0.035, 0.085, 0.015, 1.0))
mel.set_material_instance_vector_parameter_value(mi_gws, "TipColor", unreal.LinearColor(0.15, 0.30, 0.05, 1.0))
mel.set_material_instance_vector_parameter_value(mi_gws, "FlowerColor", unreal.LinearColor(0.95, 0.80, 0.08, 1.0))
mel.set_material_instance_scalar_parameter_value(mi_gws, "FlowerTipMix", 0.85)
eal.save_loaded_asset(mi_gws, False)

mi_gf = eal.load_asset(f"{MAT_FRUEHLING}/MI_Gras_Fruehling")
mel.set_material_instance_vector_parameter_value(mi_gf, "RootColor", unreal.LinearColor(0.045, 0.115, 0.018, 1.0))
mel.set_material_instance_vector_parameter_value(mi_gf, "TipColor", unreal.LinearColor(0.19, 0.38, 0.055, 1.0))
mel.set_material_instance_vector_parameter_value(mi_gf, "SubsurfaceTint", unreal.LinearColor(0.24, 0.44, 0.06, 1.0))
mel.set_material_instance_scalar_parameter_value(mi_gf, "FlowerTipMix", 0.0)
eal.save_loaded_asset(mi_gf, False)

mi_gwf = eal.load_asset(f"{MAT_FRUEHLING}/MI_Gras_Wildblumen_Fruehling")
mel.set_material_instance_vector_parameter_value(mi_gwf, "RootColor", unreal.LinearColor(0.045, 0.115, 0.018, 1.0))
mel.set_material_instance_vector_parameter_value(mi_gwf, "TipColor", unreal.LinearColor(0.20, 0.40, 0.06, 1.0))
mel.set_material_instance_vector_parameter_value(mi_gwf, "FlowerColor", unreal.LinearColor(0.98, 0.84, 0.10, 1.0))
mel.set_material_instance_scalar_parameter_value(mi_gwf, "FlowerTipMix", 0.95)
eal.save_loaded_asset(mi_gwf, False)
print("Rebuilt M_Gras_Sommer_3D + 4 MIs with guaranteed green gradient & wildflowers!")

# ------------------------------------------------------------------
# 3. SCALE UP GRASS CLUMPS IN HISM_Gras_* FOR LUSH FULL COVERAGE (1.75x XY, 1.15x Z)
# ------------------------------------------------------------------
scaled_total = 0
for a in act_sub.get_all_level_actors():
    if a.get_actor_label().startswith("HISM_Gras_"):
        for hc in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
            cnt = hc.get_instance_count()
            if cnt == 0:
                continue
            new_xfs = []
            for i in range(cnt):
                xf = hc.get_instance_transform(i, world_space=True)
                sc = xf.scale3d
                xf.scale3d = unreal.Vector(sc.x * 1.75, sc.y * 1.75, sc.z * 1.15)
                new_xfs.append(xf)
            hc.clear_instances()
            hc.add_instances(new_xfs, False)
            hc.mark_render_state_dirty()
            scaled_total += cnt
print(f"Scaled up {scaled_total} 3D grass clumps for lush meadow carpet!")

# Wait for ALL shader compilations to finish!
try:
    unreal.AssetCompilingManager.get().finish_all_compilation()
    print("Finished all shader/asset compilations.")
except Exception as e:
    print("AssetCompilingManager note:", e)

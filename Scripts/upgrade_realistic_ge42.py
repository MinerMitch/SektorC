import unreal, json

mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

PBR = "/Game/SektorC/Materials/Textures/PBR_Real"
def load_tex(cat, suffix):
    p = f"{PBR}/T_PBR_{cat}_{suffix}"
    t = unreal.load_asset(p)
    if not t:
        raise RuntimeError(f"Missing texture: {p}")
    return t

def add_expr(mat, cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)

def add_scalar(mat, name, default, x, y):
    e = add_expr(mat, unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", float(default))
    return e

def add_vector(mat, name, rgba, x, y):
    e = add_expr(mat, unreal.MaterialExpressionVectorParameter, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", unreal.LinearColor(rgba[0], rgba[1], rgba[2], rgba[3] if len(rgba) > 3 else 1.0))
    return e

def add_tex_param(mat, name, tex, sampler_type, x, y):
    e = add_expr(mat, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("texture", tex)
    e.set_editor_property("sampler_type", sampler_type)
    return e

def add_const(mat, val, x, y):
    e = add_expr(mat, unreal.MaterialExpressionConstant, x, y)
    e.set_editor_property("r", float(val))
    return e

def add_const3(mat, r, g, b, x, y):
    e = add_expr(mat, unreal.MaterialExpressionConstant3Vector, x, y)
    e.set_editor_property("constant", unreal.LinearColor(r, g, b, 1.0))
    return e

def add_mul(mat, a, b, x, y, a_out="", b_out=""):
    e = add_expr(mat, unreal.MaterialExpressionMultiply, x, y)
    mel.connect_material_expressions(a, a_out, e, "A")
    mel.connect_material_expressions(b, b_out, e, "B")
    return e

def add_add(mat, a, b, x, y, a_out="", b_out=""):
    e = add_expr(mat, unreal.MaterialExpressionAdd, x, y)
    mel.connect_material_expressions(a, a_out, e, "A")
    mel.connect_material_expressions(b, b_out, e, "B")
    return e

def add_div(mat, a, b, x, y, a_out="", b_out=""):
    e = add_expr(mat, unreal.MaterialExpressionDivide, x, y)
    mel.connect_material_expressions(a, a_out, e, "A")
    mel.connect_material_expressions(b, b_out, e, "B")
    return e

def add_lerp(mat, a, b, alpha, x, y, a_out="", b_out="", alpha_out=""):
    e = add_expr(mat, unreal.MaterialExpressionLinearInterpolate, x, y)
    mel.connect_material_expressions(a, a_out, e, "A")
    mel.connect_material_expressions(b, b_out, e, "B")
    mel.connect_material_expressions(alpha, alpha_out, e, "Alpha")
    return e

def add_clamp(mat, inp, mn, mx, x, y, inp_out=""):
    e = add_expr(mat, unreal.MaterialExpressionClamp, x, y)
    e.set_editor_property("min_default", float(mn))
    e.set_editor_property("max_default", float(mx))
    mel.connect_material_expressions(inp, inp_out, e, "")
    return e

def add_mask(mat, inp, r, g, b, a, x, y, inp_out=""):
    e = add_expr(mat, unreal.MaterialExpressionComponentMask, x, y)
    e.set_editor_property("r", r)
    e.set_editor_property("g", g)
    e.set_editor_property("b", b)
    e.set_editor_property("a", a)
    mel.connect_material_expressions(inp, inp_out, e, "")
    return e

def build_world_uv_xy(mat, tile_param, x, y):
    wp = add_expr(mat, unreal.MaterialExpressionWorldPosition, x - 400, y)
    xy = add_mask(mat, wp, True, True, False, False, x - 200, y)
    uv = add_div(mat, xy, tile_param, x, y)
    return wp, uv

def build_triplanar_uvs_and_weights(mat, tile_param, x, y):
    """Returns (wp, uv_xy, uv_xz, uv_yz, w_x, w_y, w_z) for clean World-Space Triplanar projection."""
    wp = add_expr(mat, unreal.MaterialExpressionWorldPosition, x - 700, y)
    scaled_wp = add_div(mat, wp, tile_param, x - 500, y)
    uv_xy = add_mask(mat, scaled_wp, True, True, False, False, x - 300, y - 120)
    uv_xz = add_mask(mat, scaled_wp, True, False, True, False, x - 300, y)
    uv_yz = add_mask(mat, scaled_wp, False, True, True, False, x - 300, y + 120)

    wn = add_expr(mat, unreal.MaterialExpressionVertexNormalWS, x - 700, y + 320)
    abs_n = add_expr(mat, unreal.MaterialExpressionAbs, x - 520, y + 320)
    mel.connect_material_expressions(wn, "", abs_n, "")
    pow_n = add_expr(mat, unreal.MaterialExpressionPower, x - 360, y + 320)
    pow_n.set_editor_property("const_exponent", 4.0)
    mel.connect_material_expressions(abs_n, "", pow_n, "Base")

    nx = add_mask(mat, pow_n, True, False, False, False, x - 200, y + 260)
    ny = add_mask(mat, pow_n, False, True, False, False, x - 200, y + 330)
    nz = add_mask(mat, pow_n, False, False, True, False, x - 200, y + 400)
    s_xy = add_add(mat, nx, ny, x - 60, y + 290)
    s_all = add_add(mat, s_xy, nz, x + 60, y + 340)
    eps = add_const(mat, 0.0001, x + 60, y + 430)
    s_safe = add_add(mat, s_all, eps, x + 180, y + 360)

    wx = add_div(mat, nx, s_safe, x + 320, y + 260)
    wy = add_div(mat, ny, s_safe, x + 320, y + 330)
    wz = add_div(mat, nz, s_safe, x + 320, y + 400)
    return wp, uv_xy, uv_xz, uv_yz, wx, wy, wz

def sample_triplanar(mat, param_name, tex, sampler_type, uv_xy, uv_xz, uv_yz, wx, wy, wz, x, y, out_pin="RGB"):
    """Samples a single TextureObjectParameter across XY, XZ, YZ and blends by triplanar weights."""
    to = add_expr(mat, unreal.MaterialExpressionTextureObjectParameter, x - 320, y)
    to.set_editor_property("parameter_name", param_name)
    to.set_editor_property("texture", tex)
    to.set_editor_property("sampler_type", sampler_type)

    def make_sample(uv, sy):
        s = add_expr(mat, unreal.MaterialExpressionTextureSample, x - 120, sy)
        s.set_editor_property("sampler_type", sampler_type)
        mel.connect_material_expressions(to, "", s, "TextureObject")
        mel.connect_material_expressions(uv, "", s, "UVs")
        return s

    s_xy = make_sample(uv_xy, y - 140)
    s_xz = make_sample(uv_xz, y)
    s_yz = make_sample(uv_yz, y + 140)

    m_xy = add_mul(mat, s_xy, wz, x + 100, y - 140, a_out=out_pin)
    m_xz = add_mul(mat, s_xz, wy, x + 100, y, a_out=out_pin)
    m_yz = add_mul(mat, s_yz, wx, x + 100, y + 140, a_out=out_pin)

    a1 = add_add(mat, m_xy, m_xz, x + 260, y - 60)
    a2 = add_add(mat, a1, m_yz, x + 400, y)
    return a2

def build_normal_strength(mat, norm_expr, strength_param, x, y, norm_out=""):
    """Scales X,Y of a tangent normal by strength_param and normalizes."""
    rg = add_mask(mat, norm_expr, True, True, False, False, x, y, inp_out=norm_out)
    b = add_mask(mat, norm_expr, False, False, True, False, x, y + 90, inp_out=norm_out)
    rg_s = add_mul(mat, rg, strength_param, x + 160, y)
    app = add_expr(mat, unreal.MaterialExpressionAppendVector, x + 320, y + 30)
    mel.connect_material_expressions(rg_s, "", app, "A")
    mel.connect_material_expressions(b, "", app, "B")
    nrm = add_expr(mat, unreal.MaterialExpressionNormalize, x + 460, y + 30)
    mel.connect_material_expressions(app, "", nrm, "")
    return nrm

def build_dual_macro_noise(mat, wp, strength_param, x, y):
    """Dual-scale world-space noise (15m + 40m) centered around 1.0 to eliminate tiling."""
    n1 = add_expr(mat, unreal.MaterialExpressionNoise, x, y)
    n1.set_editor_property("scale", 0.00065)  # ~15m
    n1.set_editor_property("levels", 3)
    mel.connect_material_expressions(wp, "", n1, "Position")

    n2 = add_expr(mat, unreal.MaterialExpressionNoise, x, y + 140)
    n2.set_editor_property("scale", 0.00025)  # ~40m
    n2.set_editor_property("levels", 2)
    mel.connect_material_expressions(wp, "", n2, "Position")

    half = add_const(mat, 0.5, x + 180, y + 70)
    avg = add_lerp(mat, n1, n2, half, x + 300, y + 40)
    # avg is roughly [-1, 1] -> multiply by strength_param and add 1.0 -> clamp [0.72, 1.18]
    delta = add_mul(mat, avg, strength_param, x + 460, y + 40)
    one = add_const(mat, 1.0, x + 460, y + 130)
    mult = add_add(mat, one, delta, x + 600, y + 60)
    return add_clamp(mat, mult, 0.72, 1.18, x + 740, y + 60)

def try_wire_displacement(mat, disp_expr, mag_param, x, y, disp_out=""):
    """Enables Nanite Tessellation and connects Displacement if supported cleanly."""
    try:
        mat.set_editor_property("enable_tessellation", True)
        # Center displacement around 0.5 -> (disp - 0.5) * mag + 0.5? In UE5 MP_DISPLACEMENT expects [0..1] * magnitude,
        # or directly disp * mag (with Center=0.5 in Material Displacement settings). Let's connect disp * mag directly!
        disp_scaled = add_mul(mat, disp_expr, mag_param, x, y, a_out=disp_out)
        mel.connect_material_property(disp_scaled, "", unreal.MaterialProperty.MP_DISPLACEMENT)
        return True
    except Exception as e:
        print("DISP_WARN:", mat.get_name(), e)
        return False

def compile_and_save(mat):
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat, only_if_is_dirty=False)
    stats = mel.get_statistics(mat)
    return {
        "name": mat.get_name(),
        "tex_samples": stats.num_pixel_shader_instructions if hasattr(stats, "num_pixel_shader_instructions") else 0,
    }

report = {"masters": {}, "instances": {}, "nanite": {}}

# ==============================================================================
# 1. UPGRADE M_Env_Road_Realistic (Roads, Park Paths, Railway Ballast)
# ==============================================================================
m_road = unreal.load_asset("/Game/SektorC/Materials/Environment/M_Env_Road_Realistic")
mel.delete_all_material_expressions(m_road)

t_asph_d = load_tex("asphalt", "diff")
t_asph_n = load_tex("asphalt", "nor_dx")
t_asph_r = load_tex("asphalt", "rough")
t_asph_ao = load_tex("asphalt", "ao")
t_asph_disp = load_tex("asphalt", "disp")

tile_r = add_scalar(m_road, "TileSizeCm", 360.0, -1600, -200)
wp_r, uv_r = build_world_uv_xy(m_road, tile_r, -1200, -200)

# Base Albedo + Tint + Dual-Scale Macro Variation + Snow blend
tex_diff = add_tex_param(m_road, "BaseTexture", t_asph_d, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, -900, -450)
mel.connect_material_expressions(uv_r, "", tex_diff, "UVs")
tint_r = add_vector(m_road, "TintColor", (0.58, 0.59, 0.61, 1.0), -900, -220)
macro_str_r = add_scalar(m_road, "MacroVariationStrength", 0.16, -1200, 120)
macro_r = build_dual_macro_noise(m_road, wp_r, macro_str_r, -950, 100)

col_t = add_mul(m_road, tex_diff, tint_r, -550, -350, a_out="RGB")
col_m = add_mul(m_road, col_t, macro_r, -320, -300)

# Puddle mask (low-frequency world noise)
puddle_noise = add_expr(m_road, unreal.MaterialExpressionNoise, -950, 420)
puddle_noise.set_editor_property("scale", 0.0014)
puddle_noise.set_editor_property("levels", 3)
mel.connect_material_expressions(wp_r, "", puddle_noise, "Position")
# Map noise > 0.22 to puddle [0..1]
sub_p = add_expr(m_road, unreal.MaterialExpressionSubtract, -740, 420)
sub_p.set_editor_property("const_b", 0.22)
mel.connect_material_expressions(puddle_noise, "", sub_p, "A")
mul_p = add_expr(m_road, unreal.MaterialExpressionMultiply, -580, 420)
mul_p.set_editor_property("const_b", 4.5)
mel.connect_material_expressions(sub_p, "", mul_p, "A")
puddle_raw = add_clamp(m_road, mul_p, 0.0, 1.0, -420, 420)
puddle_str = add_scalar(m_road, "PuddleStrength", 0.65, -420, 520)
puddle_mask = add_mul(m_road, puddle_raw, puddle_str, -240, 450)

# Darken wet asphalt slightly in puddles
wet_dark = add_mul(m_road, col_m, add_const(m_road, 0.62, -240, -180), -100, -240)
col_wet = add_lerp(m_road, col_m, wet_dark, puddle_mask, 80, -260)

# Snow blend (kept for season compatibility)
snow_amt = add_scalar(m_road, "SnowAmount", 0.0, -100, -80)
use_win = add_scalar(m_road, "UseWinterBlend", 1.0, -100, -10)
snow_alpha = add_mul(m_road, snow_amt, use_win, 80, -60)
snow_col = add_const3(m_road, 0.78, 0.80, 0.84, 80, -150)
col_final = add_lerp(m_road, col_wet, snow_col, snow_alpha, 260, -200)
mel.connect_material_property(col_final, "", unreal.MaterialProperty.MP_BASE_COLOR)

# Roughness (2K RoughnessMap remapped [RoughnessMin..RoughnessMax] -> lerped to PuddleRoughness in puddles)
tex_rough = add_tex_param(m_road, "RoughnessMap", t_asph_r, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 680)
mel.connect_material_expressions(uv_r, "", tex_rough, "UVs")
r_min = add_scalar(m_road, "RoughnessMin", 0.62, -620, 640)
r_max = add_scalar(m_road, "RoughnessMax", 0.88, -620, 720)
rough_base = add_lerp(m_road, r_min, r_max, tex_rough, -380, 680, alpha_out="R")
puddle_rough = add_scalar(m_road, "PuddleRoughness", 0.06, -380, 790)
rough_wet = add_lerp(m_road, rough_base, puddle_rough, puddle_mask, -120, 700)
mel.connect_material_property(rough_wet, "", unreal.MaterialProperty.MP_ROUGHNESS)

# Specular & Metallic
spec_r = add_scalar(m_road, "Specular", 0.56, 80, 560)
mel.connect_material_property(spec_r, "", unreal.MaterialProperty.MP_SPECULAR)
metal_r = add_scalar(m_road, "Metallic", 0.0, 80, 640)
mel.connect_material_property(metal_r, "", unreal.MaterialProperty.MP_METALLIC)

# Normal (2K NormalDX * NormalStrength, flattened in puddles)
tex_norm = add_tex_param(m_road, "NormalMap", t_asph_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -900, 960)
mel.connect_material_expressions(uv_r, "", tex_norm, "UVs")
n_str = add_scalar(m_road, "NormalStrength", 1.35, -620, 1080)
norm_scaled = build_normal_strength(m_road, tex_norm, n_str, -620, 940, norm_out="RGB")
flat_n = add_const3(m_road, 0.0, 0.0, 1.0, -80, 1080)
norm_wet = add_lerp(m_road, norm_scaled, flat_n, puddle_mask, 120, 960)
mel.connect_material_property(norm_wet, "", unreal.MaterialProperty.MP_NORMAL)

# AO (2K AOMap)
tex_ao = add_tex_param(m_road, "AOMap", t_asph_ao, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 1240)
mel.connect_material_expressions(uv_r, "", tex_ao, "UVs")
mel.connect_material_property(tex_ao, "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)

# Displacement (2K Heightmap -> Nanite Tessellation)
tex_disp = add_tex_param(m_road, "DisplacementMap", t_asph_disp, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 1480)
mel.connect_material_expressions(uv_r, "", tex_disp, "UVs")
disp_mag_r = add_scalar(m_road, "DisplacementMagnitude", 2.0, -600, 1540)
road_disp_ok = try_wire_displacement(m_road, tex_disp, disp_mag_r, -300, 1480, disp_out="R")

report["masters"]["M_Env_Road_Realistic"] = {"disp_enabled": road_disp_ok, **compile_and_save(m_road)}

# ==============================================================================
# 2. UPGRADE M_Env_PBR_Master (Triplanar Buildings: Plaster, Stone Plinth, Roof Tiles)
# ==============================================================================
m_pbr = unreal.load_asset("/Game/SektorC/Materials/Environment/M_Env_PBR_Master")
mel.delete_all_material_expressions(m_pbr)

t_pl_d = load_tex("plaster", "diff")
t_pl_n = load_tex("plaster", "nor_dx")
t_pl_r = load_tex("plaster", "rough")
t_pl_ao = load_tex("plaster", "ao")
t_pl_disp = load_tex("plaster", "disp")

tile_p = add_scalar(m_pbr, "TileSizeCm", 350.0, -2100, -100)
wp_p, uv_xy, uv_xz, uv_yz, wx, wy, wz = build_triplanar_uvs_and_weights(m_pbr, tile_p, -1500, -100)

# Triplanar Albedo
tri_diff = sample_triplanar(m_pbr, "BaseTexture", t_pl_d, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, uv_xy, uv_xz, uv_yz, wx, wy, wz, -800, -480, "RGB")
tint_p = add_vector(m_pbr, "TintColor", (0.72, 0.68, 0.60, 1.0), -600, -220)
macro_str_p = add_scalar(m_pbr, "MacroVariationStrength", 0.16, -1100, 420)
macro_p = build_dual_macro_noise(m_pbr, wp_p, macro_str_p, -850, 400)

# Triplanar AO (also subtly modulates albedo crevices!)
tri_ao = sample_triplanar(m_pbr, "AOMap", t_pl_ao, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, uv_xy, uv_xz, uv_yz, wx, wy, wz, -800, 1180, "R")
ao_albedo = add_lerp(m_pbr, add_const(m_pbr, 0.72, -320, 1120), add_const(m_pbr, 1.0, -320, 1180), tri_ao, -120, 1140)

p_col1 = add_mul(m_pbr, tri_diff, tint_p, -260, -380)
p_col2 = add_mul(m_pbr, p_col1, macro_p, -80, -300)
p_col3 = add_mul(m_pbr, p_col2, ao_albedo, 100, -260)

snow_amt_p = add_scalar(m_pbr, "SnowAmount", 0.0, -80, -100)
use_win_p = add_scalar(m_pbr, "UseWinterBlend", 0.0, -80, -30)
snow_a_p = add_mul(m_pbr, snow_amt_p, use_win_p, 100, -60)
# Snow primarily on upward-facing surfaces (wz)
snow_top = add_mul(m_pbr, snow_a_p, wz, 220, -60)
p_col_final = add_lerp(m_pbr, p_col3, add_const3(m_pbr, 0.80, 0.82, 0.86, 220, -150), snow_top, 380, -200)
mel.connect_material_property(p_col_final, "", unreal.MaterialProperty.MP_BASE_COLOR)

# Triplanar Roughness
tri_rough = sample_triplanar(m_pbr, "RoughnessMap", t_pl_r, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, uv_xy, uv_xz, uv_yz, wx, wy, wz, -800, 680, "R")
pr_min = add_scalar(m_pbr, "RoughnessMin", 0.68, -280, 620)
pr_max = add_scalar(m_pbr, "RoughnessMax", 0.92, -280, 700)
p_rough = add_lerp(m_pbr, pr_min, pr_max, tri_rough, -60, 660)
mel.connect_material_property(p_rough, "", unreal.MaterialProperty.MP_ROUGHNESS)

spec_p = add_scalar(m_pbr, "Specular", 0.5, 160, 560)
mel.connect_material_property(spec_p, "", unreal.MaterialProperty.MP_SPECULAR)

# Triplanar Normal
tri_norm = sample_triplanar(m_pbr, "NormalMap", t_pl_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, uv_xy, uv_xz, uv_yz, wx, wy, wz, -800, 920, "RGB")
pn_str = add_scalar(m_pbr, "NormalStrength", 1.15, -280, 1020)
p_norm_final = build_normal_strength(m_pbr, tri_norm, pn_str, -260, 900)
mel.connect_material_property(p_norm_final, "", unreal.MaterialProperty.MP_NORMAL)

# AO
mel.connect_material_property(tri_ao, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)

# Triplanar Displacement -> Nanite Tessellation
tri_disp = sample_triplanar(m_pbr, "DisplacementMap", t_pl_disp, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, uv_xy, uv_xz, uv_yz, wx, wy, wz, -800, 1480, "R")
disp_mag_p = add_scalar(m_pbr, "DisplacementMagnitude", 2.0, -280, 1540)
pbr_disp_ok = try_wire_displacement(m_pbr, tri_disp, disp_mag_p, -60, 1480)

report["masters"]["M_Env_PBR_Master"] = {"disp_enabled": pbr_disp_ok, **compile_and_save(m_pbr)}

# ==============================================================================
# 3. UPGRADE M_Foliage_Bark_Realistic (2K World-Space Triplanar Bark Scans)
# ==============================================================================
m_bark = unreal.load_asset("/Game/SektorC/Materials/Foliage/M_Foliage_Bark_Realistic")
mel.delete_all_material_expressions(m_bark)

t_bk_d = load_tex("bark_oak", "diff")
t_bk_n = load_tex("bark_oak", "nor_dx")
t_bk_r = load_tex("bark_oak", "rough")
t_bk_ao = load_tex("bark_oak", "ao")

tile_b = add_scalar(m_bark, "TileSizeCm", 140.0, -2100, -100)
wp_b, buv_xy, buv_xz, buv_yz, bwx, bwy, bwz = build_triplanar_uvs_and_weights(m_bark, tile_b, -1500, -100)

btri_d = sample_triplanar(m_bark, "BarkAlbedo", t_bk_d, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, buv_xy, buv_xz, buv_yz, bwx, bwy, bwz, -800, -400, "RGB")
btri_n = sample_triplanar(m_bark, "BarkNormal", t_bk_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, buv_xy, buv_xz, buv_yz, bwx, bwy, bwz, -800, 120, "RGB")
btri_r = sample_triplanar(m_bark, "BarkRoughness", t_bk_r, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, buv_xy, buv_xz, buv_yz, bwx, bwy, bwz, -800, 560, "R")
btri_ao = sample_triplanar(m_bark, "BarkAO", t_bk_ao, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, buv_xy, buv_xz, buv_yz, bwx, bwy, bwz, -800, 960, "R")

bark_tint = add_vector(m_bark, "BarkTint", (0.85, 0.82, 0.78, 1.0), -300, -220)
b_col = add_mul(m_bark, btri_d, bark_tint, -80, -340)

# Subtle moss on upward/north sides
moss_str = add_scalar(m_bark, "MossStrength", 0.22, -300, -80)
moss_mask = add_mul(m_bark, bwz, moss_str, -80, -100)
moss_col = add_const3(m_bark, 0.14, 0.22, 0.09, -80, -180)
b_col_final = add_lerp(m_bark, b_col, moss_col, moss_mask, 160, -260)
mel.connect_material_property(b_col_final, "", unreal.MaterialProperty.MP_BASE_COLOR)

# Roughness [0.78..0.94]
b_rmin = add_scalar(m_bark, "RoughnessMin", 0.78, -280, 500)
b_rmax = add_scalar(m_bark, "RoughnessMax", 0.94, -280, 580)
b_rough = add_lerp(m_bark, b_rmin, b_rmax, btri_r, -60, 540)
mel.connect_material_property(b_rough, "", unreal.MaterialProperty.MP_ROUGHNESS)

bn_str = add_scalar(m_bark, "NormalStrength", 1.45, -280, 220)
b_norm = build_normal_strength(m_bark, btri_n, bn_str, -260, 100)
mel.connect_material_property(b_norm, "", unreal.MaterialProperty.MP_NORMAL)
mel.connect_material_property(btri_ao, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)

report["masters"]["M_Foliage_Bark_Realistic"] = compile_and_save(m_bark)

# ==============================================================================
# 4. UPGRADE M_Foliage_Leaf_Realistic (2K Organic Leaf Detail + SSS + PerInstanceRandom + Wind)
# ==============================================================================
m_leaf = unreal.load_asset("/Game/SektorC/Materials/Foliage/M_Foliage_Leaf_Realistic")
mel.delete_all_material_expressions(m_leaf)
m_leaf.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
m_leaf.set_editor_property("two_sided", True)

t_lf_d = load_tex("foliage_leaf", "diff")
t_lf_n = load_tex("foliage_leaf", "nor_dx")
t_lf_r = load_tex("foliage_leaf", "rough")
t_lf_ao = load_tex("foliage_leaf", "ao")

tile_l = add_scalar(m_leaf, "TileSizeCm", 110.0, -2100, -100)
wp_l, luv_xy, luv_xz, luv_yz, lwx, lwy, lwz = build_triplanar_uvs_and_weights(m_leaf, tile_l, -1500, -100)

ltri_d = sample_triplanar(m_leaf, "LeafDetailAlbedo", t_lf_d, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, luv_xy, luv_xz, luv_yz, lwx, lwy, lwz, -800, -420, "RGB")
ltri_n = sample_triplanar(m_leaf, "LeafDetailNormal", t_lf_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, luv_xy, luv_xz, luv_yz, lwx, lwy, lwz, -800, 120, "RGB")
ltri_r = sample_triplanar(m_leaf, "LeafDetailRoughness", t_lf_r, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, luv_xy, luv_xz, luv_yz, lwx, lwy, lwz, -800, 560, "R")
ltri_ao = sample_triplanar(m_leaf, "LeafDetailAO", t_lf_ao, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, luv_xy, luv_xz, luv_yz, lwx, lwy, lwz, -800, 960, "R")

# Extract luminance-like micro-modulation from 2K organic scan so we preserve each species' exact LeafTint!
# Blend (0.72..1.28) around 1.0 using green channel of organic leaf detail + AO
l_g = add_mask(m_leaf, ltri_d, False, True, False, False, -320, -420)
l_mod = add_lerp(m_leaf, add_const(m_leaf, 0.65, -320, -340), add_const(m_leaf, 1.45, -320, -280), l_g, -120, -360)

# PerInstanceRandom warm/cool shift per tree
pir = add_expr(m_leaf, unreal.MaterialExpressionPerInstanceRandom, -520, -120)
warm_v = add_const3(m_leaf, 1.12, 1.04, 0.88, -320, -160)
cool_v = add_const3(m_leaf, 0.88, 0.98, 1.06, -320, -80)
pir_tint = add_lerp(m_leaf, cool_v, warm_v, pir, -120, -120)

leaf_tint = add_vector(m_leaf, "LeafTint", (0.04, 0.08, 0.025, 1.0), -120, -220)
l_col1 = add_mul(m_leaf, leaf_tint, l_mod, 80, -300)
l_col2 = add_mul(m_leaf, l_col1, pir_tint, 240, -240)
# Subtle inner-canopy AO darkening
l_ao_m = add_lerp(m_leaf, add_const(m_leaf, 0.62, 80, -120), add_const(m_leaf, 1.0, 80, -60), ltri_ao, 240, -100)
l_col_final = add_mul(m_leaf, l_col2, l_ao_m, 400, -200)
mel.connect_material_property(l_col_final, "", unreal.MaterialProperty.MP_BASE_COLOR)

# Subsurface Color (translucent backlit leaves in late-afternoon sun!)
sss_str = add_scalar(m_leaf, "SubsurfaceStrength", 0.50, 120, 40)
sss_boost = add_mul(m_leaf, sss_str, add_const(m_leaf, 1.6, 120, 120), 260, 60)
sss_col = add_mul(m_leaf, l_col_final, sss_boost, 420, 20)
mel.connect_material_property(sss_col, "", unreal.MaterialProperty.MP_SUBSURFACE_COLOR)

# Organic Roughness [0.42..0.74]
l_rough = add_lerp(m_leaf, add_const(m_leaf, 0.42, -260, 500), add_const(m_leaf, 0.74, -260, 580), ltri_r, -60, 540)
mel.connect_material_property(l_rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(add_const(m_leaf, 0.42, 160, 540), "", unreal.MaterialProperty.MP_SPECULAR)

# Organic 2K Leaf Normal
ln_str = add_scalar(m_leaf, "NormalStrength", 1.25, -260, 220)
l_norm = build_normal_strength(m_leaf, ltri_n, ln_str, -260, 100)
mel.connect_material_property(l_norm, "", unreal.MaterialProperty.MP_NORMAL)
mel.connect_material_property(ltri_ao, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)

# Gentle Wind WPO (SimpleGrassWind via MaterialFunction or lightweight Sine WPO)
wind_amp = add_scalar(m_leaf, "WindAmplitude", 4.5, -520, 1280)
time_e = add_expr(m_leaf, unreal.MaterialExpressionTime, -900, 1200)
wp_x = add_mask(m_leaf, wp_l, True, False, False, False, -900, 1300)
wp_phase = add_mul(m_leaf, wp_x, add_const(m_leaf, 0.008, -900, 1380), -740, 1320)
t_scaled = add_mul(m_leaf, time_e, add_const(m_leaf, 1.4, -740, 1200), -580, 1220)
phase = add_add(m_leaf, t_scaled, wp_phase, -440, 1240)
sin_e = add_expr(m_leaf, unreal.MaterialExpressionSine, -300, 1240)
sin_e.set_editor_property("period", 6.283)
mel.connect_material_expressions(phase, "", sin_e, "")
sway = add_mul(m_leaf, sin_e, wind_amp, -140, 1260)
wpo_vec = add_mul(m_leaf, sway, add_const3(m_leaf, 0.75, 0.55, 0.25, -140, 1360), 40, 1280)
mel.connect_material_property(wpo_vec, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)

report["masters"]["M_Foliage_Leaf_Realistic"] = compile_and_save(m_leaf)

# ==============================================================================
# 5. UPDATE ALL MATERIAL INSTANCES (Roads, Buildings, Roofs, Windows, Bark, Leaves)
# ==============================================================================
def set_mi_tex(mi, name, tex):
    mel.set_material_instance_texture_parameter_value(mi, name, tex)
def set_mi_scalar(mi, name, val):
    mel.set_material_instance_scalar_parameter_value(mi, name, float(val))
def set_mi_vec(mi, name, r, g, b):
    mel.set_material_instance_vector_parameter_value(mi, name, unreal.LinearColor(r, g, b, 1.0))

# 5a. Roads, Paths, Railway Ballast
road_configs = [
    ("/Game/SektorC/Materials/Environment/MI_Env_Strassen", "asphalt", 360.0, (0.58, 0.59, 0.61), 1.35, 0.60, 0.86, 0.65, 0.06, 0.58, 0.0, 2.0),
    ("/Game/SektorC/Materials/Environment/MI_Env_Wege", "gravel", 320.0, (0.82, 0.78, 0.72), 1.30, 0.74, 0.94, 0.0, 0.08, 0.45, 0.0, 3.5),
    ("/Game/SektorC/Materials/Environment/MI_Env_Gleise_Parkeisenbahn", "ballast", 300.0, (0.76, 0.73, 0.70), 1.45, 0.66, 0.92, 0.0, 0.08, 0.50, 0.05, 4.5),
]
for path, cat, tile, tint, nstr, rmin, rmax, pstr, prgh, spec, met, disp_m in road_configs:
    mi = unreal.load_asset(path)
    if not mi: continue
    set_mi_tex(mi, "BaseTexture", load_tex(cat, "diff"))
    set_mi_tex(mi, "NormalMap", load_tex(cat, "nor_dx"))
    set_mi_tex(mi, "RoughnessMap", load_tex(cat, "rough"))
    set_mi_tex(mi, "AOMap", load_tex(cat, "ao"))
    set_mi_tex(mi, "DisplacementMap", load_tex(cat, "disp"))
    set_mi_scalar(mi, "TileSizeCm", tile)
    set_mi_vec(mi, "TintColor", *tint)
    set_mi_scalar(mi, "NormalStrength", nstr)
    set_mi_scalar(mi, "RoughnessMin", rmin)
    set_mi_scalar(mi, "RoughnessMax", rmax)
    set_mi_scalar(mi, "PuddleStrength", pstr)
    set_mi_scalar(mi, "PuddleRoughness", prgh)
    set_mi_scalar(mi, "Specular", spec)
    set_mi_scalar(mi, "Metallic", met)
    set_mi_scalar(mi, "DisplacementMagnitude", disp_m)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi, only_if_is_dirty=False)
report["instances"]["roads"] = len(road_configs)

# 5b. Buildings, Stone Plinths, Roofs, Windows
ar = unreal.AssetRegistryHelpers.get_asset_registry()
env_assets = ar.get_assets_by_path("/Game/SektorC/Materials/Environment", recursive=False)
cnt_up = cnt_eg = cnt_roof = cnt_win = 0
for a in env_assets:
    if str(a.asset_class_path.asset_name) != "MaterialInstanceConstant":
        continue
    name = str(a.asset_name)
    mi = unreal.load_asset(str(a.package_name))
    if not mi or not mi.parent:
        continue
    pname = mi.parent.get_name()
    if pname == "M_Env_PBR_Master":
        if "Daecher" in name or "Dach" in name:
            is_slate = "Schiefer" in name
            set_mi_tex(mi, "BaseTexture", load_tex("roof_tiles", "diff"))
            set_mi_tex(mi, "NormalMap", load_tex("roof_tiles", "nor_dx"))
            set_mi_tex(mi, "RoughnessMap", load_tex("roof_tiles", "rough"))
            set_mi_tex(mi, "AOMap", load_tex("roof_tiles", "ao"))
            set_mi_tex(mi, "DisplacementMap", load_tex("roof_tiles", "disp"))
            if is_slate:
                set_mi_scalar(mi, "TileSizeCm", 240.0)
                set_mi_vec(mi, "TintColor", 0.28, 0.30, 0.34)
                set_mi_scalar(mi, "RoughnessMin", 0.36)
                set_mi_scalar(mi, "RoughnessMax", 0.62)
                set_mi_scalar(mi, "NormalStrength", 1.35)
                set_mi_scalar(mi, "DisplacementMagnitude", 3.0)
            else:
                set_mi_scalar(mi, "TileSizeCm", 280.0)
                set_mi_vec(mi, "TintColor", 0.92, 0.84, 0.78)
                set_mi_scalar(mi, "RoughnessMin", 0.52)
                set_mi_scalar(mi, "RoughnessMax", 0.82)
                set_mi_scalar(mi, "NormalStrength", 1.45)
                set_mi_scalar(mi, "DisplacementMagnitude", 4.0)
            cnt_roof += 1
        elif "_EG_" in name or "Erdgeschoss" in name or "Mauerwerk" in name:
            set_mi_tex(mi, "BaseTexture", load_tex("stone_plinth", "diff"))
            set_mi_tex(mi, "NormalMap", load_tex("stone_plinth", "nor_dx"))
            set_mi_tex(mi, "RoughnessMap", load_tex("stone_plinth", "rough"))
            set_mi_tex(mi, "AOMap", load_tex("stone_plinth", "ao"))
            set_mi_tex(mi, "DisplacementMap", load_tex("stone_plinth", "disp"))
            set_mi_scalar(mi, "TileSizeCm", 300.0)
            set_mi_scalar(mi, "NormalStrength", 1.35)
            set_mi_scalar(mi, "RoughnessMin", 0.78)
            set_mi_scalar(mi, "RoughnessMax", 0.95)
            set_mi_scalar(mi, "DisplacementMagnitude", 3.5)
            cnt_eg += 1
        else:
            # Upper floors (MI_Env_UP_*, Salzstrasse_37_Unterschlupf, Gebaeude, Dachgauben, Fachwerk)
            set_mi_tex(mi, "BaseTexture", load_tex("plaster", "diff"))
            set_mi_tex(mi, "NormalMap", load_tex("plaster", "nor_dx"))
            set_mi_tex(mi, "RoughnessMap", load_tex("plaster", "rough"))
            set_mi_tex(mi, "AOMap", load_tex("plaster", "ao"))
            set_mi_tex(mi, "DisplacementMap", load_tex("plaster", "disp"))
            set_mi_scalar(mi, "TileSizeCm", 350.0)
            set_mi_scalar(mi, "NormalStrength", 1.15)
            set_mi_scalar(mi, "RoughnessMin", 0.72)
            set_mi_scalar(mi, "RoughnessMax", 0.92)
            set_mi_scalar(mi, "DisplacementMagnitude", 1.5)
            cnt_up += 1
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi, only_if_is_dirty=False)
    elif pname == "M_Env_Window_Realistic":
        if "Schaufenster" in name:
            set_mi_scalar(mi, "Roughness", 0.05)
            set_mi_scalar(mi, "Specular", 0.80)
            set_mi_scalar(mi, "EmissiveIntensity", 0.85)
            set_mi_vec(mi, "TintColor", 0.16, 0.19, 0.22)
        else:
            set_mi_scalar(mi, "Roughness", 0.06)
            set_mi_scalar(mi, "Specular", 0.80)
            set_mi_scalar(mi, "EmissiveIntensity", 0.55)
            set_mi_vec(mi, "TintColor", 0.14, 0.17, 0.20)
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi, only_if_is_dirty=False)
        cnt_win += 1

report["instances"]["buildings_up"] = cnt_up
report["instances"]["buildings_eg_stone"] = cnt_eg
report["instances"]["roofs"] = cnt_roof
report["instances"]["windows"] = cnt_win

# 5c. Bark MIs (13) & Leaf MIs (41)
fol_assets = ar.get_assets_by_path("/Game/SektorC/Materials/Foliage", recursive=False)
cnt_bark = cnt_leaf = 0
for a in fol_assets:
    if str(a.asset_class_path.asset_name) != "MaterialInstanceConstant":
        continue
    name = str(a.asset_name)
    mi = unreal.load_asset(str(a.package_name))
    if not mi or not mi.parent:
        continue
    pname = mi.parent.get_name()
    if pname == "M_Foliage_Bark_Realistic":
        if "Birke" in name:
            cat = "bark_birch"
            set_mi_vec(mi, "BarkTint", 0.94, 0.93, 0.91)
            set_mi_scalar(mi, "TileSizeCm", 120.0)
            set_mi_scalar(mi, "NormalStrength", 1.30)
        elif "Kiefer" in name or "Nadel" in name:
            cat = "bark_pine"
            set_mi_vec(mi, "BarkTint", 0.88, 0.80, 0.74)
            set_mi_scalar(mi, "TileSizeCm", 140.0)
            set_mi_scalar(mi, "NormalStrength", 1.45)
        else:
            cat = "bark_oak"
            # Lift dark old procedural tint slightly so the real 2K oak bark scan isn't crushed black
            set_mi_vec(mi, "BarkTint", 0.85, 0.82, 0.78)
            set_mi_scalar(mi, "TileSizeCm", 140.0)
            set_mi_scalar(mi, "NormalStrength", 1.45)
        set_mi_tex(mi, "BarkAlbedo", load_tex(cat, "diff"))
        set_mi_tex(mi, "BarkNormal", load_tex(cat, "nor_dx"))
        set_mi_tex(mi, "BarkRoughness", load_tex(cat, "rough"))
        set_mi_tex(mi, "BarkAO", load_tex(cat, "ao"))
        set_mi_scalar(mi, "RoughnessMin", 0.78)
        set_mi_scalar(mi, "RoughnessMax", 0.92)
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi, only_if_is_dirty=False)
        cnt_bark += 1
    elif pname == "M_Foliage_Leaf_Realistic":
        set_mi_tex(mi, "LeafDetailAlbedo", load_tex("foliage_leaf", "diff"))
        set_mi_tex(mi, "LeafDetailNormal", load_tex("foliage_leaf", "nor_dx"))
        set_mi_tex(mi, "LeafDetailRoughness", load_tex("foliage_leaf", "rough"))
        set_mi_tex(mi, "LeafDetailAO", load_tex("foliage_leaf", "ao"))
        set_mi_scalar(mi, "TileSizeCm", 110.0)
        set_mi_scalar(mi, "NormalStrength", 1.25)
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi, only_if_is_dirty=False)
        cnt_leaf += 1

report["instances"]["bark"] = cnt_bark
report["instances"]["leaf"] = cnt_leaf

# ==============================================================================
# 6. ENABLE NANITE ON CITY MESHES & SUITABLE TREE MESHES
# ==============================================================================
nanite_ok = []
nanite_fail = []
sm_targets = [
    "/Game/SektorC/Environment/SM_Karte_v5_Gebaeude",
    "/Game/SektorC/Environment/SM_Karte_v5_Strassen_Wege_Gleise",
]
# Also add Sommer/Fruehling/Winter tree StaticMeshes
fol_sm_assets = ar.get_assets_by_path("/Game/SektorC/Foliage", recursive=True)
for a in fol_sm_assets:
    if str(a.asset_class_path.asset_name) == "StaticMesh":
        sm_targets.append(str(a.package_name))

for p in sm_targets:
    try:
        sm = unreal.load_asset(p)
        if not sm: continue
        ns = sm.get_editor_property("nanite_settings")
        if not ns.enabled:
            ns.enabled = True
            # Preserve exact surface detail for displacement on city meshes
            sm.set_editor_property("nanite_settings", ns)
            eal.save_loaded_asset(sm, only_if_is_dirty=False)
        nanite_ok.append(p.split("/")[-1])
    except Exception as e:
        nanite_fail.append(f"{p.split('/')[-1]}: {e}")

report["nanite"] = {"enabled_count": len(nanite_ok), "failed": nanite_fail}

# Save current level L_Schlossberg
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
saved_level = les.save_current_level()
report["saved_level"] = bool(saved_level)

print("UPGRADE_JSON_START")
print(json.dumps(report, indent=2))
print("UPGRADE_JSON_END")
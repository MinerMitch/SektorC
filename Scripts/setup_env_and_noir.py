# -*- coding: utf-8 -*-
r"""
Sektor C - Triplanare Umgebungs-Materialien (53 Slots auf SM_Karte_v5_*)
und The-Saboteur-Noir-Post-Process (M_PP_Noir_SektorC + PPV_Noir_SektorC).
Modi: --masters (mit RHI: Master-Materialien kompilieren) | --instances (mit -NullRHI: Instanzen, Slots, PPV)
"""
import os
import sys
import csv
import unreal

LOG = lambda m: unreal.log("[Sektor C Env/Noir] " + str(m))
CSV_PATH = r"D:\SektorC\Assets\05_Materialien_Masken_Winter\01_Materialien\material_zuordnung.csv"
TEX_STD = "/Game/SektorC/Materials/Textures/Standard"
TEX_WIN = "/Game/SektorC/Materials/Textures/Winter"
ENV_MAT_DIR = "/Game/SektorC/Materials/Environment"
PP_MAT_DIR = "/Game/SektorC/Materials/PostProcess"
ENV_MESH_DIR = "/Game/SektorC/Environment"
LEVEL = "/Game/SektorC/Maps/L_Schlossberg"
MESH_NAMES = ["SM_Karte_v5_Gebaeude", "SM_Karte_v5_Wasser", "SM_Karte_v5_Strassen_Wege_Gleise"]


def connect(mel, src, src_out, dst, dst_in):
    if not mel.connect_material_expressions(src, src_out, dst, dst_in):
        raise RuntimeError(f"Connect failed: {src.get_name()}.{src_out} -> {dst.get_name()}.{dst_in}")


def fnum(s, default=0.0):
    s = (s or "").strip().replace(",", ".")
    return float(s) if s else default


def parse_tint(s):
    s = (s or "").strip()
    if not s:
        return unreal.LinearColor(1.0, 1.0, 1.0, 1.0)
    parts = [fnum(p, 1.0) for p in s.split("/")]
    if len(parts) == 3:
        return unreal.LinearColor(parts[0], parts[1], parts[2], 1.0)
    return unreal.LinearColor(1.0, 1.0, 1.0, 1.0)


def read_csv():
    out = {}
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            key = (r.get("mesh_material_v4") or "").strip()
            if key:
                out[key] = r
    return out


def build_env_master():
    eal = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    tools = unreal.AssetToolsHelpers.get_asset_tools()

    mat_path = f"{ENV_MAT_DIR}/M_Env_Triplanar_Master"
    if eal.does_asset_exist(mat_path):
        mat = eal.load_asset(mat_path)
        mel.delete_all_material_expressions(mat)
    else:
        mat = tools.create_asset("M_Env_Triplanar_Master", ENV_MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())

    def_base = eal.load_asset(f"{TEX_STD}/T_Putz_Neutral")
    def_win = eal.load_asset(f"{TEX_WIN}/T_Boden_Erde_Schnee")

    p_base_tex = mel.create_material_expression(mat, unreal.MaterialExpressionTextureObjectParameter, -1100, -200)
    p_base_tex.set_editor_property("parameter_name", "BaseTexture")
    p_base_tex.set_editor_property("texture", def_base)

    p_win_tex = mel.create_material_expression(mat, unreal.MaterialExpressionTextureObjectParameter, -1100, 300)
    p_win_tex.set_editor_property("parameter_name", "WinterTexture")
    p_win_tex.set_editor_property("texture", def_win)

    p_tile = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -1500, 80)
    p_tile.set_editor_property("parameter_name", "TileSizeCm")
    p_tile.set_editor_property("default_value", 400.0)

    p_tint = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -450, -320)
    p_tint.set_editor_property("parameter_name", "TintColor")
    p_tint.set_editor_property("default_value", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))

    p_snow = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 620)
    p_snow.set_editor_property("parameter_name", "SnowAmount")
    p_snow.set_editor_property("default_value", 0.0)

    p_use_win = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 720)
    p_use_win.set_editor_property("parameter_name", "UseWinterBlend")
    p_use_win.set_editor_property("default_value", 0.0)

    p_rgh = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -400, 820)
    p_rgh.set_editor_property("parameter_name", "Roughness")
    p_rgh.set_editor_property("default_value", 0.85)

    p_wrgh = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -400, 920)
    p_wrgh.set_editor_property("parameter_name", "WinterRoughness")
    p_wrgh.set_editor_property("default_value", 0.75)

    p_met = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, 100, 960)
    p_met.set_editor_property("parameter_name", "Metallic")
    p_met.set_editor_property("default_value", 0.0)

    p_spec = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, 100, 1060)
    p_spec.set_editor_property("parameter_name", "Specular")
    p_spec.set_editor_property("default_value", 0.5)

    wp = mel.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, -1500, -40)
    wp_div = mel.create_material_expression(mat, unreal.MaterialExpressionDivide, -1320, 0)
    connect(mel, wp, "", wp_div, "A")
    connect(mel, p_tile, "", wp_div, "B")

    def mask(src, r, g, b, x, y):
        m = mel.create_material_expression(mat, unreal.MaterialExpressionComponentMask, x, y)
        m.set_editor_property("r", r); m.set_editor_property("g", g); m.set_editor_property("b", b); m.set_editor_property("a", False)
        connect(mel, src, "", m, "")
        return m

    uv_yz = mask(wp_div, False, True, True, -1120, -40)
    uv_xz = mask(wp_div, True, False, True, -1120, 40)
    uv_xy = mask(wp_div, True, True, False, -1120, 120)

    vn = mel.create_material_expression(mat, unreal.MaterialExpressionVertexNormalWS, -1500, -340)
    vn_abs = mel.create_material_expression(mat, unreal.MaterialExpressionAbs, -1320, -340)
    connect(mel, vn, "", vn_abs, "")
    c4 = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -1320, -260)
    c4.set_editor_property("r", 4.0)
    vn_pow = mel.create_material_expression(mat, unreal.MaterialExpressionPower, -1160, -320)
    connect(mel, vn_abs, "", vn_pow, "Base"); connect(mel, c4, "", vn_pow, "Exp")

    nx = mask(vn_pow, True, False, False, -980, -420)
    ny = mask(vn_pow, False, True, False, -980, -340)
    nz = mask(vn_pow, False, False, True, -980, -260)
    eps = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -980, -180)
    eps.set_editor_property("r", 0.0001)

    s1 = mel.create_material_expression(mat, unreal.MaterialExpressionAdd, -820, -380)
    connect(mel, nx, "", s1, "A"); connect(mel, ny, "", s1, "B")
    s2 = mel.create_material_expression(mat, unreal.MaterialExpressionAdd, -820, -240)
    connect(mel, nz, "", s2, "A"); connect(mel, eps, "", s2, "B")
    nsum = mel.create_material_expression(mat, unreal.MaterialExpressionAdd, -680, -310)
    connect(mel, s1, "", nsum, "A"); connect(mel, s2, "", nsum, "B")

    def div_w(num, y):
        d = mel.create_material_expression(mat, unreal.MaterialExpressionDivide, -540, y)
        connect(mel, num, "", d, "A"); connect(mel, nsum, "", d, "B")
        return d

    wx, wy, wz = div_w(nx, -420), div_w(ny, -340), div_w(nz, -260)

    def sample_triplanar(tex_param, y_base):
        s_x = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -820, y_base)
        s_x.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
        connect(mel, tex_param, "", s_x, "Tex"); connect(mel, uv_yz, "", s_x, "UVs")

        s_y = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -820, y_base + 140)
        s_y.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
        connect(mel, tex_param, "", s_y, "Tex"); connect(mel, uv_xz, "", s_y, "UVs")

        s_z = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -820, y_base + 280)
        s_z.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
        connect(mel, tex_param, "", s_z, "Tex"); connect(mel, uv_xy, "", s_z, "UVs")

        mx = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -560, y_base)
        connect(mel, s_x, "RGB", mx, "A"); connect(mel, wx, "", mx, "B")
        my = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -560, y_base + 140)
        connect(mel, s_y, "RGB", my, "A"); connect(mel, wy, "", my, "B")
        mz = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -560, y_base + 280)
        connect(mel, s_z, "RGB", mz, "A"); connect(mel, wz, "", mz, "B")

        a1 = mel.create_material_expression(mat, unreal.MaterialExpressionAdd, -400, y_base + 60)
        connect(mel, mx, "", a1, "A"); connect(mel, my, "", a1, "B")
        a2 = mel.create_material_expression(mat, unreal.MaterialExpressionAdd, -260, y_base + 140)
        connect(mel, a1, "", a2, "A"); connect(mel, mz, "", a2, "B")
        return a2

    base_tri = sample_triplanar(p_base_tex, -60)
    win_tri = sample_triplanar(p_win_tex, 380)

    tinted = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -120, 40)
    connect(mel, base_tri, "", tinted, "A"); connect(mel, p_tint, "", tinted, "B")

    snow_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -380, 660)
    connect(mel, p_snow, "", snow_mul, "A"); connect(mel, p_use_win, "", snow_mul, "B")
    eff_snow = mel.create_material_expression(mat, unreal.MaterialExpressionSaturate, -240, 660)
    connect(mel, snow_mul, "", eff_snow, "")

    col_lerp = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, 80, 140)
    connect(mel, tinted, "", col_lerp, "A"); connect(mel, win_tri, "", col_lerp, "B"); connect(mel, eff_snow, "", col_lerp, "Alpha")

    rgh_lerp = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, 80, 840)
    connect(mel, p_rgh, "", rgh_lerp, "A"); connect(mel, p_wrgh, "", rgh_lerp, "B"); connect(mel, eff_snow, "", rgh_lerp, "Alpha")

    mel.connect_material_property(col_lerp, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rgh_lerp, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(p_met, "", unreal.MaterialProperty.MP_METALLIC)
    mel.connect_material_property(p_spec, "", unreal.MaterialProperty.MP_SPECULAR)

    mel.layout_material_expressions(mat)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    LOG("M_Env_Triplanar_Master kompiliert & gespeichert.")
    return mat


def build_noir_master():
    eal = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    tools = unreal.AssetToolsHelpers.get_asset_tools()

    mat_path = f"{PP_MAT_DIR}/M_PP_Noir_SektorC"
    if eal.does_asset_exist(mat_path):
        mat = eal.load_asset(mat_path)
        mel.delete_all_material_expressions(mat)
    else:
        mat = tools.create_asset("M_PP_Noir_SektorC", PP_MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())

    mat.set_editor_property("material_domain", unreal.MaterialDomain.MD_POST_PROCESS)
    mat.set_editor_property("blendable_location", unreal.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)

    def mask(src, src_out, r, g, b, x, y):
        m = mel.create_material_expression(mat, unreal.MaterialExpressionComponentMask, x, y)
        m.set_editor_property("r", r); m.set_editor_property("g", g); m.set_editor_property("b", b); m.set_editor_property("a", False)
        connect(mel, src, src_out, m, "")
        return m

    st = mel.create_material_expression(mat, unreal.MaterialExpressionSceneTexture, -1200, 0)
    st.set_editor_property("scene_texture_id", unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0)
    rgb = mask(st, "Color", True, True, True, -980, 0)

    p_noir = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 500)
    p_noir.set_editor_property("parameter_name", "NoirStrength"); p_noir.set_editor_property("default_value", 0.85)

    p_contrast = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -760, -180)
    p_contrast.set_editor_property("parameter_name", "NoirContrast"); p_contrast.set_editor_property("default_value", 1.12)

    p_red_str = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -420, 320)
    p_red_str.set_editor_property("parameter_name", "RedAccentStrength"); p_red_str.set_editor_property("default_value", 0.85)

    p_red_thr = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -800, 260)
    p_red_thr.set_editor_property("parameter_name", "RedThreshold"); p_red_thr.set_editor_property("default_value", 0.14)

    p_red_shp = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 320)
    p_red_shp.set_editor_property("parameter_name", "RedSharpness"); p_red_shp.set_editor_property("default_value", 6.0)

    p_rad = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -960, 740)
    p_rad.set_editor_property("parameter_name", "ColorReturnRadius"); p_rad.set_editor_property("default_value", 0.0)

    p_orig = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -1180, 620)
    p_orig.set_editor_property("parameter_name", "ColorReturnOrigin")
    p_orig.set_editor_property("default_value", unreal.LinearColor(-3104.0, 26860.0, 523.0, 0.0))

    luma_c = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -980, -160)
    luma_c.set_editor_property("constant", unreal.LinearColor(0.2126, 0.7152, 0.0722, 1.0))
    lum = mel.create_material_expression(mat, unreal.MaterialExpressionDotProduct, -760, -80)
    connect(mel, rgb, "", lum, "A"); connect(mel, luma_c, "", lum, "B")
    eps = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -760, 20)
    eps.set_editor_property("r", 0.0001)
    lum_safe = mel.create_material_expression(mat, unreal.MaterialExpressionMax, -580, -60)
    connect(mel, lum, "", lum_safe, "A"); connect(mel, eps, "", lum_safe, "B")
    noir_gray = mel.create_material_expression(mat, unreal.MaterialExpressionPower, -400, -100)
    connect(mel, lum_safe, "", noir_gray, "Base"); connect(mel, p_contrast, "", noir_gray, "Exp")

    ch_r = mask(rgb, "", True, False, False, -820, 120)
    ch_g = mask(rgb, "", False, True, False, -820, 180)
    ch_b = mask(rgb, "", False, False, True, -820, 240)
    max_gb = mel.create_material_expression(mat, unreal.MaterialExpressionMax, -660, 200)
    connect(mel, ch_g, "", max_gb, "A"); connect(mel, ch_b, "", max_gb, "B")
    r_minus_gb = mel.create_material_expression(mat, unreal.MaterialExpressionSubtract, -520, 160)
    connect(mel, ch_r, "", r_minus_gb, "A"); connect(mel, max_gb, "", r_minus_gb, "B")
    r_minus_thr = mel.create_material_expression(mat, unreal.MaterialExpressionSubtract, -380, 180)
    connect(mel, r_minus_gb, "", r_minus_thr, "A"); connect(mel, p_red_thr, "", r_minus_thr, "B")
    r_scaled = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -240, 200)
    connect(mel, r_minus_thr, "", r_scaled, "A"); connect(mel, p_red_shp, "", r_scaled, "B")
    r_sat = mel.create_material_expression(mat, unreal.MaterialExpressionSaturate, -100, 200)
    connect(mel, r_scaled, "", r_sat, "")
    red_mask = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, 40, 240)
    connect(mel, r_sat, "", red_mask, "A"); connect(mel, p_red_str, "", red_mask, "B")

    wp = mel.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, -1180, 520)
    orig_xyz = mask(p_orig, "", True, True, True, -980, 620)
    dist = mel.create_material_expression(mat, unreal.MaterialExpressionDistance, -760, 580)
    connect(mel, wp, "", dist, "A"); connect(mel, orig_xyz, "", dist, "B")

    c_soft = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -760, 820)
    c_soft.set_editor_property("r", 0.15)
    c_one = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -600, 860)
    c_one.set_editor_property("r", 1.0)
    soft_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -600, 760)
    connect(mel, p_rad, "", soft_mul, "A"); connect(mel, c_soft, "", soft_mul, "B")
    soft = mel.create_material_expression(mat, unreal.MaterialExpressionMax, -440, 780)
    connect(mel, soft_mul, "", soft, "A"); connect(mel, c_one, "", soft, "B")

    rad_sub = mel.create_material_expression(mat, unreal.MaterialExpressionSubtract, -560, 640)
    connect(mel, p_rad, "", rad_sub, "A"); connect(mel, dist, "", rad_sub, "B")
    rad_div = mel.create_material_expression(mat, unreal.MaterialExpressionDivide, -300, 680)
    connect(mel, rad_sub, "", rad_div, "A"); connect(mel, soft, "", rad_div, "B")
    ret_mask = mel.create_material_expression(mat, unreal.MaterialExpressionSaturate, -140, 680)
    connect(mel, rad_div, "", ret_mask, "")

    inv_red = mel.create_material_expression(mat, unreal.MaterialExpressionOneMinus, 180, 260)
    connect(mel, red_mask, "", inv_red, "")
    inv_ret = mel.create_material_expression(mat, unreal.MaterialExpressionOneMinus, 180, 660)
    connect(mel, ret_mask, "", inv_ret, "")

    w1 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, 320, 420)
    connect(mel, p_noir, "", w1, "A"); connect(mel, inv_red, "", w1, "B")
    w2 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, 460, 480)
    connect(mel, w1, "", w2, "A"); connect(mel, inv_ret, "", w2, "B")
    w_final = mel.create_material_expression(mat, unreal.MaterialExpressionSaturate, 600, 480)
    connect(mel, w2, "", w_final, "")

    out_lerp = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, 760, 120)
    connect(mel, rgb, "", out_lerp, "A"); connect(mel, noir_gray, "", out_lerp, "B"); connect(mel, w_final, "", out_lerp, "Alpha")

    mel.connect_material_property(out_lerp, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.layout_material_expressions(mat)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    LOG("M_PP_Noir_SektorC kompiliert & gespeichert.")
    return mat


def run_instances():
    eal = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    env_master = eal.load_asset(f"{ENV_MAT_DIR}/M_Env_Triplanar_Master")
    pp_master = eal.load_asset(f"{PP_MAT_DIR}/M_PP_Noir_SektorC")
    if not env_master or not pp_master:
        raise RuntimeError("Master-Materialien fehlen! Erst --masters ausfuehren.")

    csv_map = read_csv()
    assigned_total = 0
    for mesh_name in MESH_NAMES:
        sm = eal.load_asset(f"{ENV_MESH_DIR}/{mesh_name}")
        if not sm:
            raise RuntimeError("Mesh fehlt: " + mesh_name)
        new_slots = []
        for idx, slot in enumerate(sm.static_materials):
            slot_name = str(slot.material_slot_name)
            row = csv_map.get(slot_name)
            if not row:
                new_slots.append(slot)
                continue

            mi_name = f"MI_Env_{slot_name}"
            mi_path = f"{ENV_MAT_DIR}/{mi_name}"
            if eal.does_asset_exist(mi_path):
                mi = eal.load_asset(mi_path)
            else:
                mi = tools.create_asset(mi_name, ENV_MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())

            mel.set_material_instance_parent(mi, env_master)
            tex_file = os.path.splitext(os.path.basename((row.get("texturdatei") or "").strip()))[0]
            win_file = os.path.splitext(os.path.basename((row.get("wintertextur_akt1") or "").strip()))[0]
            tex_asset = eal.load_asset(f"{TEX_STD}/{tex_file}") if tex_file else None
            win_asset = eal.load_asset(f"{TEX_WIN}/{win_file}") if win_file else None

            if tex_asset:
                mel.set_material_instance_texture_parameter_value(mi, "BaseTexture", tex_asset)
            if win_asset:
                mel.set_material_instance_texture_parameter_value(mi, "WinterTexture", win_asset)
                mel.set_material_instance_scalar_parameter_value(mi, "UseWinterBlend", 1.0)
            else:
                mel.set_material_instance_scalar_parameter_value(mi, "UseWinterBlend", 0.0)

            mel.set_material_instance_vector_parameter_value(mi, "TintColor", parse_tint(row.get("farbfaktor_putz_linear")))
            rgh = fnum(row.get("rauheit"), 0.85)
            wrgh = 0.35 if slot_name.startswith("Wasser") else 0.75
            mel.set_material_instance_scalar_parameter_value(mi, "Roughness", rgh)
            mel.set_material_instance_scalar_parameter_value(mi, "WinterRoughness", wrgh)
            mel.set_material_instance_scalar_parameter_value(mi, "SnowAmount", 0.0)

            grp = (row.get("gruppe") or "").strip().lower()
            art = (row.get("art") or "").strip().lower()
            if "fenster" in slot_name.lower():
                tile_cm = 250.0
            elif grp == "dach":
                tile_cm = 350.0
            elif grp in ("wasser", "boden"):
                tile_cm = 500.0
            elif "fachwerk" in art:
                tile_cm = 350.0
            else:
                tile_cm = 400.0
            mel.set_material_instance_scalar_parameter_value(mi, "TileSizeCm", tile_cm)
            mel.set_material_instance_scalar_parameter_value(mi, "Specular", 0.8 if grp == "wasser" else 0.5)
            mel.update_material_instance(mi)

            new_slot = unreal.StaticMaterial(material_interface=mi, material_slot_name=slot.material_slot_name)
            new_slots.append(new_slot)
            assigned_total += 1

        sm.set_editor_property("static_materials", new_slots)
        eal.save_loaded_asset(sm)
        LOG(f"{mesh_name}: {len(new_slots)} Slots mit MI_Env_* belegt & gespeichert.")

    # MI_PP_Noir_SektorC
    mi_pp_path = f"{PP_MAT_DIR}/MI_PP_Noir_SektorC"
    if eal.does_asset_exist(mi_pp_path):
        mi_pp = eal.load_asset(mi_pp_path)
    else:
        mi_pp = tools.create_asset("MI_PP_Noir_SektorC", PP_MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi_pp, pp_master)
    mel.set_material_instance_scalar_parameter_value(mi_pp, "NoirStrength", 0.85)
    mel.set_material_instance_scalar_parameter_value(mi_pp, "NoirContrast", 1.12)
    mel.set_material_instance_scalar_parameter_value(mi_pp, "RedAccentStrength", 0.85)
    mel.set_material_instance_scalar_parameter_value(mi_pp, "RedThreshold", 0.14)
    mel.set_material_instance_scalar_parameter_value(mi_pp, "RedSharpness", 6.0)
    mel.set_material_instance_scalar_parameter_value(mi_pp, "ColorReturnRadius", 0.0)
    mel.set_material_instance_vector_parameter_value(mi_pp, "ColorReturnOrigin", unreal.LinearColor(-3104.0, 26860.0, 523.0, 0.0))
    mel.update_material_instance(mi_pp)

    # PPV im Level
    les.load_level(LEVEL)
    ppv = None
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == "PPV_Noir_SektorC":
            ppv = a
            break
    if ppv is None:
        ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 500), unreal.Rotator(0, 0, 0))
        ppv.set_actor_label("PPV_Noir_SektorC")
    ppv.set_folder_path("00_Atmosphaere")
    ppv.set_editor_property("unbound", True)

    settings = ppv.get_editor_property("settings")
    wb = unreal.WeightedBlendable(weight=1.0, object=mi_pp)
    settings.set_editor_property("weighted_blendables", unreal.WeightedBlendables(array=[wb]))
    ppv.set_editor_property("settings", settings)

    eal.save_directory("/Game/SektorC/Materials", only_if_is_dirty=False, recursive=True)
    eal.save_directory("/Game/SektorC/Environment", only_if_is_dirty=False, recursive=True)
    ok = les.save_current_level()
    LOG(f"Gesamt zugewiesene Slots: {assigned_total}, PPV_Noir_SektorC (unbound={ppv.get_editor_property('unbound')}), Level gespeichert: {ok}")


if __name__ == "__main__":
    mode = os.environ.get("SEKTORC_PHASE", "all")
    if mode in ("all", "masters"):
        build_env_master()
        build_noir_master()
    if mode in ("all", "instances"):
        run_instances()
    LOG(f"================ FERTIG ({mode}) ================")

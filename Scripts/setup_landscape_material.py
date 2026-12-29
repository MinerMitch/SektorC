# -*- coding: utf-8 -*-
r"""
Sektor C - Landscape Material (M_Landscape_SektorC + MI_Landscape_SektorC)
und 8 Layer-Weightmaps fuer SC_Landscape_Schlossberg in L_Schlossberg.
"""
import os
import unreal

LOG = lambda m: unreal.log("[Sektor C LS] " + str(m))
MASK_DIR = r"D:\SektorC\Assets\05_Materialien_Masken_Winter\02_Landscape_Masken"
TEX_STD = "/Game/SektorC/Materials/Textures/Standard"
TEX_WIN = "/Game/SektorC/Materials/Textures/Winter"
MAT_DIR = "/Game/SektorC/Materials"
LI_DIR = "/Game/SektorC/Landscape/LayerInfo"
LEVEL = "/Game/SektorC/Maps/L_Schlossberg"

# (layer_name, mask_file, std_tex, win_tex, rough_summer, rough_winter)
LAYERS = [
    ("Basis",    "LM_Basis_Restboden_1009.png", "T_Boden_Erde",  "T_Boden_Erde_Schnee",  0.95, 0.78),
    ("Park",     "LM_Park_1009.png",            "T_Park_Rasen",  "T_Park_Rasen_Schnee",  0.95, 0.75),
    ("Strassen", "LM_Strassen_1009.png",        "T_Asphalt",     "T_Asphalt_Schnee",     0.90, 0.72),
    ("Wasser",   "LM_Wasser_1009.png",          "T_Wasser",      "T_Wasser_Eis_Schnee",  0.08, 0.35),
    ("Wald",     "LM_Wald_Gebuesch_1009.png",   "T_Wald_Boden",  "T_Wald_Boden_Schnee",  0.95, 0.78),
    ("Wiese",    "LM_Wiese_Rasen_1009.png",     "T_Rasen_Wiese", "T_Rasen_Wiese_Schnee", 0.95, 0.75),
    ("Wege",     "LM_Wege_1009.png",            "T_Weg_Kies",    "T_Weg_Kies_Schnee",    0.90, 0.75),
    ("Ufer",     "LM_Ufer_1009.png",            "T_Weg_Kies",    "T_Boden_Erde_Schnee",  0.92, 0.78),
]


def connect(mel, src, src_out, dst, dst_in):
    ok = mel.connect_material_expressions(src, src_out, dst, dst_in)
    if not ok:
        raise RuntimeError(f"Verbindung fehlgeschlagen: {src.get_name()}.{src_out} -> {dst.get_name()}.{dst_in}")


def connect_layer(mel, src, src_out, blend_node, layer_name):
    for pin in ("Layer " + layer_name, layer_name):
        if mel.connect_material_expressions(src, src_out, blend_node, pin):
            return
    raise RuntimeError(f"Layer-Pin nicht gefunden fuer '{layer_name}' auf {blend_node.get_name()}")


def build_material():
    eal = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    tools = unreal.AssetToolsHelpers.get_asset_tools()

    mat_path = f"{MAT_DIR}/M_Landscape_SektorC"
    if eal.does_asset_exist(mat_path):
        mat = eal.load_asset(mat_path)
        mel.delete_all_material_expressions(mat)
        LOG("Bestehendes Master-Material neu aufgebaut: " + mat_path)
    else:
        mat = tools.create_asset("M_Landscape_SektorC", MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
        LOG("Neues Master-Material angelegt: " + mat_path)

    # Globale Parameter & Landscape-UVs
    coords = mel.create_material_expression(mat, unreal.MaterialExpressionLandscapeLayerCoords, -1400, 0)
    coords.set_editor_property("mapping_scale", 0.25)  # 1 Tile = 4 Quads = 5,4 m

    p_tiling = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -1400, 140)
    p_tiling.set_editor_property("parameter_name", "GlobalTiling")
    p_tiling.set_editor_property("default_value", 1.0)

    uv_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -1180, 40)
    connect(mel, coords, "", uv_mul, "A")
    connect(mel, p_tiling, "", uv_mul, "B")

    p_snow = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -900, -240)
    p_snow.set_editor_property("parameter_name", "SnowAmount")
    p_snow.set_editor_property("default_value", 0.0)

    p_rough_mul = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, 0, 520)
    p_rough_mul.set_editor_property("parameter_name", "RoughnessMultiplier")
    p_rough_mul.set_editor_property("default_value", 1.0)

    # LayerBlend Nodes fuer BaseColor & Roughness
    blend_col = mel.create_material_expression(mat, unreal.MaterialExpressionLandscapeLayerBlend, -120, 0)
    blend_rgh = mel.create_material_expression(mat, unreal.MaterialExpressionLandscapeLayerBlend, -120, 420)

    col_inputs = []
    rgh_inputs = []
    for idx, (name, _, _, _, r_sum, _) in enumerate(LAYERS):
        bi_c = unreal.LayerBlendInput()
        bi_c.set_editor_property("layer_name", name)
        bi_c.set_editor_property("blend_type", unreal.LandscapeLayerBlendType.LB_WEIGHT_BLEND)
        bi_c.set_editor_property("preview_weight", 1.0 if idx == 0 else 0.0)
        col_inputs.append(bi_c)

        bi_r = unreal.LayerBlendInput()
        bi_r.set_editor_property("layer_name", name)
        bi_r.set_editor_property("blend_type", unreal.LandscapeLayerBlendType.LB_WEIGHT_BLEND)
        bi_r.set_editor_property("preview_weight", 1.0 if idx == 0 else 0.0)
        rgh_inputs.append(bi_r)

    blend_col.set_editor_property("layers", col_inputs)
    blend_rgh.set_editor_property("layers", rgh_inputs)

    # Pro Layer: Standard + Winter TextureSample (Shared: Wrap) -> Lerp(SnowAmount) -> LayerBlend
    for idx, (name, _, std_name, win_name, r_sum, r_win) in enumerate(LAYERS):
        y = idx * 320
        tex_s = eal.load_asset(f"{TEX_STD}/{std_name}")
        tex_w = eal.load_asset(f"{TEX_WIN}/{win_name}")
        if not tex_s or not tex_w:
            raise RuntimeError(f"Textur fehlt fuer Layer {name}: {std_name} / {win_name}")

        ts_s = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -900, y)
        ts_s.set_editor_property("texture", tex_s)
        ts_s.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
        connect(mel, uv_mul, "", ts_s, "UVs")

        ts_w = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -900, y + 140)
        ts_w.set_editor_property("texture", tex_w)
        ts_w.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
        connect(mel, uv_mul, "", ts_w, "UVs")

        lerp_c = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -520, y + 40)
        connect(mel, ts_s, "RGB", lerp_c, "A")
        connect(mel, ts_w, "RGB", lerp_c, "B")
        connect(mel, p_snow, "", lerp_c, "Alpha")
        connect_layer(mel, lerp_c, "", blend_col, name)

        # Roughness Lerp (Sommer -> Winter)
        c_rs = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -720, y + 230)
        c_rs.set_editor_property("r", r_sum)
        c_rw = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -720, y + 275)
        c_rw.set_editor_property("r", r_win)
        lerp_r = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -520, y + 240)
        connect(mel, c_rs, "", lerp_r, "A")
        connect(mel, c_rw, "", lerp_r, "B")
        connect(mel, p_snow, "", lerp_r, "Alpha")
        connect_layer(mel, lerp_r, "", blend_rgh, name)

    # RoughnessMultiplier + Clamp(0.04, 1.0)
    rgh_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, 140, 420)
    connect(mel, blend_rgh, "", rgh_mul, "A")
    connect(mel, p_rough_mul, "", rgh_mul, "B")

    rgh_clamp = mel.create_material_expression(mat, unreal.MaterialExpressionClamp, 300, 420)
    rgh_clamp.set_editor_property("min_default", 0.04)
    rgh_clamp.set_editor_property("max_default", 1.0)
    connect(mel, rgh_mul, "", rgh_clamp, "")

    mel.connect_material_property(blend_col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rgh_clamp, "", unreal.MaterialProperty.MP_ROUGHNESS)

    mel.layout_material_expressions(mat)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    LOG("Master-Material kompiliert & gespeichert.")

    # Material Instance
    mi_path = f"{MAT_DIR}/MI_Landscape_SektorC"
    if eal.does_asset_exist(mi_path):
        mi = eal.load_asset(mi_path)
    else:
        mi = tools.create_asset("MI_Landscape_SektorC", MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, mat)
    mel.set_material_instance_scalar_parameter_value(mi, "SnowAmount", 0.0)
    mel.set_material_instance_scalar_parameter_value(mi, "GlobalTiling", 1.0)
    mel.set_material_instance_scalar_parameter_value(mi, "RoughnessMultiplier", 1.0)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi)
    LOG("Material Instance gespeichert: " + mi_path)
    return mat, mi


def apply_to_landscape(mi):
    eal = unreal.EditorAssetLibrary
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ls_sub = unreal.get_editor_subsystem(unreal.LandscapeEditorSubsystem)

    les.load_level(LEVEL)
    landscapes = ls_sub.get_landscapes()
    if not landscapes:
        raise RuntimeError("Kein Landscape in L_Schlossberg gefunden!")
    ls = landscapes[0]
    LOG("Landscape gefunden: " + ls.get_actor_label())

    ls.set_editor_property("landscape_material", mi)

    existing_names = {str(n) for n in ls.get_target_layer_names()}
    LOG("Vorhandene Target-Layer: " + str(sorted(existing_names)))

    for name, mask_file, _, _, _, _ in LAYERS:
        mask_path = os.path.join(MASK_DIR, mask_file)
        if not os.path.isfile(mask_path):
            raise RuntimeError("Maske fehlt: " + mask_path)

        li = ls.get_target_layer_info(name) if name in existing_names else None
        if li is None:
            li = ls_sub.create_target_layer_info(name, LI_DIR)
            eal.save_loaded_asset(li)
            if name in existing_names:
                ls.set_target_layer_info(name, li)
            else:
                ls.add_target_layer(name, li)
                existing_names.add(name)

        ls_sub.import_weightmap_from_file(ls, "Layer", name, mask_path, resample=False, flip_y=False)
        data = ls_sub.get_weightmap_data(ls, "Layer", name)
        nz = sum(1 for v in data if v > 0)
        LOG(f"Layer '{name}': Weightmap importiert ({mask_file}), samples={len(data)}, non_zero={nz}, max={max(data)}")

    eal.save_directory("/Game/SektorC/Materials", only_if_is_dirty=False, recursive=True)
    eal.save_directory("/Game/SektorC/Landscape", only_if_is_dirty=False, recursive=True)
    ok = les.save_current_level()
    LOG(f"Level gespeichert: {ok}")

    # Abschluss-Check
    assigned = ls.get_editor_property("landscape_material")
    final_layers = [str(n) for n in ls.get_target_layer_names()]
    LOG(f"CHECK: Material={assigned.get_path_name() if assigned else None}, TargetLayers({len(final_layers)})={final_layers}")


if __name__ == "__main__":
    _, mi = build_material()
    apply_to_landscape(mi)
    LOG("================ FERTIG ================")

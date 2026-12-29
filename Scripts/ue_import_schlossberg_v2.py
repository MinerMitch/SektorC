
import unreal, os

ASSET_DIR = "/Game/SektorC/Requisiten/Schlossberg_v2"
MAT_DIR = ASSET_DIR + "/Materials"
FBX_DIR = r"D:\SektorC\Assets\Requisiten_Schlossberg_v2"

unreal.EditorAssetLibrary.make_directory(ASSET_DIR)
unreal.EditorAssetLibrary.make_directory(MAT_DIR)

# ------------------------------------------------------------------
# 1. Create Master PBR Material with World-Space Snow & Macro Variation
# ------------------------------------------------------------------
mel = unreal.MaterialEditingLibrary
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

master_path = MAT_DIR + "/M_Schlossberg_Prop_Snow"
if unreal.EditorAssetLibrary.does_asset_exist(master_path):
    master = unreal.EditorAssetLibrary.load_asset(master_path)
    mel.delete_all_material_expressions(master)
else:
    factory = unreal.MaterialFactoryNew()
    master = asset_tools.create_asset("M_Schlossberg_Prop_Snow", MAT_DIR, unreal.Material, factory)

master.set_editor_property("used_with_instanced_static_meshes", True)
master.set_editor_property("used_with_nanite", True)

# BaseColor param
p_base = mel.create_material_expression(master, unreal.MaterialExpressionVectorParameter, -800, -300)
p_base.set_editor_property("parameter_name", "BaseColor")
p_base.set_editor_property("default_value", unreal.LinearColor(0.28, 0.25, 0.22, 1.0))

# SnowColor param
p_snow_col = mel.create_material_expression(master, unreal.MaterialExpressionVectorParameter, -800, -100)
p_snow_col.set_editor_property("parameter_name", "SnowColor")
p_snow_col.set_editor_property("default_value", unreal.LinearColor(0.84, 0.87, 0.91, 1.0))

# Scalar params
p_rough = mel.create_material_expression(master, unreal.MaterialExpressionScalarParameter, -800, 120)
p_rough.set_editor_property("parameter_name", "Roughness")
p_rough.set_editor_property("default_value", 0.82)

p_metal = mel.create_material_expression(master, unreal.MaterialExpressionScalarParameter, -800, 220)
p_metal.set_editor_property("parameter_name", "Metallic")
p_metal.set_editor_property("default_value", 0.0)

p_snow_amt = mel.create_material_expression(master, unreal.MaterialExpressionScalarParameter, -800, 340)
p_snow_amt.set_editor_property("parameter_name", "SnowAmount")
p_snow_amt.set_editor_property("default_value", 0.88)

p_var = mel.create_material_expression(master, unreal.MaterialExpressionScalarParameter, -800, 440)
p_var.set_editor_property("parameter_name", "WeatheringVariation")
p_var.set_editor_property("default_value", 0.16)

# World-space noise for stone/plaster/wood macro weathering
wp = mel.create_material_expression(master, unreal.MaterialExpressionWorldPosition, -1100, -520)
noise_w = mel.create_material_expression(master, unreal.MaterialExpressionNoise, -860, -520)
noise_w.set_editor_property("scale", 0.015)
noise_w.set_editor_property("levels", 3)
mel.connect_material_expressions(wp, "", noise_w, "Position")

# Multiply noise (-1..1) by WeatheringVariation and add 1.0
mul_var = mel.create_material_expression(master, unreal.MaterialExpressionMultiply, -600, -480)
mel.connect_material_expressions(noise_w, "", mul_var, "A")
mel.connect_material_expressions(p_var, "", mul_var, "B")

c_one = mel.create_material_expression(master, unreal.MaterialExpressionConstant, -600, -380)
c_one.set_editor_property("r", 1.0)
add_var = mel.create_material_expression(master, unreal.MaterialExpressionAdd, -440, -440)
mel.connect_material_expressions(mul_var, "", add_var, "A")
mel.connect_material_expressions(c_one, "", add_var, "B")

base_varied = mel.create_material_expression(master, unreal.MaterialExpressionMultiply, -280, -340)
mel.connect_material_expressions(p_base, "", base_varied, "A")
mel.connect_material_expressions(add_var, "", base_varied, "B")

# World-space snow mask from VertexNormalWS.Z
vn = mel.create_material_expression(master, unreal.MaterialExpressionVertexNormalWS, -900, 560)
mask_z = mel.create_material_expression(master, unreal.MaterialExpressionComponentMask, -700, 560)
mask_z.set_editor_property("r", False)
mask_z.set_editor_property("g", False)
mask_z.set_editor_property("b", True)
mel.connect_material_expressions(vn, "", mask_z, "")

# Smooth snow threshold: clamp((NormalZ - 0.58) * 3.5, 0, 1) * SnowAmount
c_thr = mel.create_material_expression(master, unreal.MaterialExpressionConstant, -700, 680)
c_thr.set_editor_property("r", 0.58)
sub_thr = mel.create_material_expression(master, unreal.MaterialExpressionSubtract, -520, 580)
mel.connect_material_expressions(mask_z, "", sub_thr, "A")
mel.connect_material_expressions(c_thr, "", sub_thr, "B")

c_sharp = mel.create_material_expression(master, unreal.MaterialExpressionConstant, -520, 700)
c_sharp.set_editor_property("r", 3.5)
mul_sharp = mel.create_material_expression(master, unreal.MaterialExpressionMultiply, -360, 580)
mel.connect_material_expressions(sub_thr, "", mul_sharp, "A")
mel.connect_material_expressions(c_sharp, "", mul_sharp, "B")

clamp_snow = mel.create_material_expression(master, unreal.MaterialExpressionClamp, -220, 580)
mel.connect_material_expressions(mul_sharp, "", clamp_snow, "")

snow_mask = mel.create_material_expression(master, unreal.MaterialExpressionMultiply, -80, 520)
mel.connect_material_expressions(clamp_snow, "", snow_mask, "A")
mel.connect_material_expressions(p_snow_amt, "", snow_mask, "B")

# Lerp BaseColor -> SnowColor
lerp_col = mel.create_material_expression(master, unreal.MaterialExpressionLinearInterpolate, 120, -180)
mel.connect_material_expressions(base_varied, "", lerp_col, "A")
mel.connect_material_expressions(p_snow_col, "", lerp_col, "B")
mel.connect_material_expressions(snow_mask, "", lerp_col, "Alpha")

# Lerp Roughness -> 0.88 (snow)
c_snow_r = mel.create_material_expression(master, unreal.MaterialExpressionConstant, -80, 180)
c_snow_r.set_editor_property("r", 0.88)
lerp_r = mel.create_material_expression(master, unreal.MaterialExpressionLinearInterpolate, 120, 120)
mel.connect_material_expressions(p_rough, "", lerp_r, "A")
mel.connect_material_expressions(c_snow_r, "", lerp_r, "B")
mel.connect_material_expressions(snow_mask, "", lerp_r, "Alpha")

# Lerp Metallic -> 0.0 (snow)
c_zero = mel.create_material_expression(master, unreal.MaterialExpressionConstant, -80, 300)
c_zero.set_editor_property("r", 0.0)
lerp_m = mel.create_material_expression(master, unreal.MaterialExpressionLinearInterpolate, 120, 260)
mel.connect_material_expressions(p_metal, "", lerp_m, "A")
mel.connect_material_expressions(c_zero, "", lerp_m, "B")
mel.connect_material_expressions(snow_mask, "", lerp_m, "Alpha")

mel.connect_material_property(lerp_col, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(lerp_r, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(lerp_m, "", unreal.MaterialProperty.MP_METALLIC)
mel.recompile_material(master)
unreal.EditorAssetLibrary.save_asset(master_path)
print("MASTER MATERIAL CREATED:", master_path)

# ------------------------------------------------------------------
# 2. Create Material Instances for all Chemnitz Wall/Fence/Prop surfaces
# ------------------------------------------------------------------
MI_SPECS = {
    "M_Mauer_Moertel":        ((0.16, 0.15, 0.14), 0.94, 0.00, 0.85, 0.14),
    "M_Mauer_Porphyr_Braun":  ((0.26, 0.16, 0.14), 0.88, 0.00, 0.85, 0.22),
    "M_Mauer_Porphyr_Grau":   ((0.22, 0.21, 0.20), 0.88, 0.00, 0.85, 0.20),
    "M_Mauer_Abdeckplatte":   ((0.33, 0.30, 0.27), 0.82, 0.00, 0.92, 0.16),
    "M_Mauer_Klinker":        ((0.27, 0.13, 0.10), 0.84, 0.00, 0.80, 0.18),
    "M_Mauer_Putz_Alt":       ((0.40, 0.38, 0.34), 0.90, 0.00, 0.80, 0.18),
    "M_Metall_Schmiedeeisen": ((0.06, 0.07, 0.08), 0.42, 0.85, 0.55, 0.10),
    "M_Metall_Anthrazit":     ((0.08, 0.09, 0.10), 0.38, 0.85, 0.55, 0.08),
    "M_Holz_Zaun_Dunkel":     ((0.15, 0.11, 0.08), 0.86, 0.00, 0.78, 0.18),
    "M_Holz_Zaun_Hell":       ((0.23, 0.17, 0.12), 0.84, 0.00, 0.78, 0.20),
    "M_Beton_Sockel":         ((0.24, 0.24, 0.23), 0.90, 0.00, 0.82, 0.14),
    "M_Verteiler_Gehaeuse":   ((0.52, 0.53, 0.51), 0.65, 0.05, 0.88, 0.12),
    "M_Infotafel_Grafik":     ((0.72, 0.70, 0.64), 0.42, 0.00, 0.20, 0.05),
    "M_Poller_Rot":           ((0.62, 0.07, 0.06), 0.32, 0.10, 0.45, 0.05),
    "M_Poller_Weiss":         ((0.84, 0.84, 0.82), 0.32, 0.05, 0.45, 0.04),
}

mi_map = {}
mi_factory = unreal.MaterialInstanceConstantFactoryNew()
for mname, (col, r, met, snow, var) in MI_SPECS.items():
    mp = f"{MAT_DIR}/MI_{mname}"
    if unreal.EditorAssetLibrary.does_asset_exist(mp):
        mi = unreal.EditorAssetLibrary.load_asset(mp)
    else:
        mi = asset_tools.create_asset(f"MI_{mname}", MAT_DIR, unreal.MaterialInstanceConstant, mi_factory)
    mel.set_material_instance_parent(mi, master)
    mel.set_material_instance_vector_parameter_value(mi, "BaseColor", unreal.LinearColor(col[0], col[1], col[2], 1.0))
    mel.set_material_instance_scalar_parameter_value(mi, "Roughness", r)
    mel.set_material_instance_scalar_parameter_value(mi, "Metallic", met)
    mel.set_material_instance_scalar_parameter_value(mi, "SnowAmount", snow)
    mel.set_material_instance_scalar_parameter_value(mi, "WeatheringVariation", var)
    unreal.EditorAssetLibrary.save_asset(mp)
    mi_map[mname] = mi
print(f"CREATED {len(mi_map)} MATERIAL INSTANCES")

# ------------------------------------------------------------------
# 3. Import all 9 FBX meshes & assign PBR Snow Material Instances + Collision
# ------------------------------------------------------------------
MESH_NAMES = [
    "SM_Stuetzmauer_Schlossberg",
    "SM_Mauer_Bruchstein_Park",
    "SM_Mauer_Vorgarten",
    "SM_Zaun_Schmiedeeisen",
    "SM_Gelaender_Schlossteich",
    "SM_Zaun_Garten",
    "SM_Verteilerkasten_Chemnitz",
    "SM_Infotafel_Schlossteich",
    "SM_Poller_Chemnitz",
]

tasks = []
for name in MESH_NAMES:
    fbx_path = os.path.join(FBX_DIR, f"{name}.fbx")
    t = unreal.AssetImportTask()
    t.filename = fbx_path
    t.destination_path = ASSET_DIR
    t.destination_name = name
    t.replace_existing = True
    t.automated = True
    t.save = True
    opts = unreal.FbxImportUI()
    opts.import_mesh = True
    opts.import_materials = False
    opts.import_textures = False
    opts.import_as_skeletal = False
    opts.static_mesh_import_data.combine_meshes = True
    opts.static_mesh_import_data.auto_generate_collision = True
    t.options = opts
    tasks.append(t)

asset_tools.import_asset_tasks(tasks)

for name in MESH_NAMES:
    mp = f"{ASSET_DIR}/{name}"
    sm = unreal.EditorAssetLibrary.load_asset(mp)
    if not sm:
        print("IMPORT FAILED:", name)
        continue
    # Assign matching MI to each slot by slot name
    slots = sm.get_editor_property("static_materials")
    assigned = 0
    for i, slot in enumerate(slots):
        sname = str(slot.material_slot_name)
        for k, mi in mi_map.items():
            if k in sname:
                sm.set_material(i, mi)
                assigned += 1
                break
    # Ensure simple box collision is present
    bb = sm.get_bounding_box()
    unreal.EditorAssetLibrary.save_asset(mp)
    print(f"IMPORTED {name}: slots={len(slots)} assigned={assigned} bb=({bb.min.x:.0f},{bb.min.y:.0f},{bb.min.z:.0f})..({bb.max.x:.0f},{bb.max.y:.0f},{bb.max.z:.0f})")

# ------------------------------------------------------------------
# 4. FIX WIESEN (WINTER MEADOWS): PCG Grass Winter MIs + Landscape Snow Tuning
# ------------------------------------------------------------------
pcg_mat_dir = "/Game/SektorC/PCG/Materials"
pcg_parent = unreal.EditorAssetLibrary.load_asset(pcg_mat_dir + "/M_PCG_Grass_Realistic")
if pcg_parent:
    winter_grass_specs = {
        "MI_PCG_Gras_Winter": {
            "RootColor": (0.14, 0.12, 0.08),
            "TipColor": (0.62, 0.61, 0.56),      # Frosted dry winter grass tips!
            "VariationTintA": (0.78, 0.80, 0.82),
            "VariationTintB": (1.12, 1.06, 0.96),
            "SubsurfaceTint": (0.45, 0.44, 0.38),
            "Roughness": 0.78,
            "WindIntensity": 0.07,
            "WindSpeed": 0.24,
        },
        "MI_PCG_Wildkraut_Winter": {
            "RootColor": (0.13, 0.10, 0.07),
            "TipColor": (0.50, 0.47, 0.41),      # Dry frosted winter stalks!
            "VariationTintA": (0.80, 0.82, 0.84),
            "VariationTintB": (1.10, 1.02, 0.90),
            "SubsurfaceTint": (0.38, 0.36, 0.30),
            "Roughness": 0.80,
            "WindIntensity": 0.06,
            "WindSpeed": 0.20,
        },
    }
    created_pcg = {}
    for wname, spec in winter_grass_specs.items():
        wpath = f"{pcg_mat_dir}/{wname}"
        if unreal.EditorAssetLibrary.does_asset_exist(wpath):
            wmi = unreal.EditorAssetLibrary.load_asset(wpath)
        else:
            wmi = asset_tools.create_asset(wname, pcg_mat_dir, unreal.MaterialInstanceConstant, mi_factory)
        mel.set_material_instance_parent(wmi, pcg_parent)
        for k, v in spec.items():
            if isinstance(v, tuple):
                mel.set_material_instance_vector_parameter_value(wmi, k, unreal.LinearColor(v[0], v[1], v[2], 1.0))
            else:
                mel.set_material_instance_scalar_parameter_value(wmi, k, v)
        unreal.EditorAssetLibrary.save_asset(wpath)
        created_pcg[wname] = wmi
        print("WINTER PCG MI SAVED:", wpath)

    # Assign to PCG grass & wildkraut meshes
    for mesh_path, target_mi in [
        ("/Game/SektorC/PCG/Meshes/SM_PCG_Gras_Kurz", created_pcg["MI_PCG_Gras_Winter"]),
        ("/Game/SektorC/PCG/Meshes/SM_PCG_Gras_Lang", created_pcg["MI_PCG_Gras_Winter"]),
        ("/Game/SektorC/PCG/Meshes/SM_PCG_Wildkraut", created_pcg["MI_PCG_Wildkraut_Winter"]),
    ]:
        pm = unreal.EditorAssetLibrary.load_asset(mesh_path)
        if pm:
            pm.set_material(0, target_mi)
            unreal.EditorAssetLibrary.save_asset(mesh_path)
            print("ASSIGNED WINTER GRASS MI TO:", mesh_path)

# Tune Landscape MI so winter meadows show realistic snow + subtle frozen grass/slope variation (not flat 95% white)
lmi = unreal.EditorAssetLibrary.load_asset("/Game/SektorC/Materials/MI_Landscape_SektorC")
if lmi:
    mel.set_material_instance_scalar_parameter_value(lmi, "SnowAmount", 0.86)
    mel.set_material_instance_scalar_parameter_value(lmi, "RoughnessMultiplier", 0.96)
    unreal.EditorAssetLibrary.save_asset("/Game/SektorC/Materials/MI_Landscape_SektorC")
    print("UPDATED MI_Landscape_SektorC: SnowAmount=0.86, RoughnessMultiplier=0.96")



import unreal, os

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
atools = unreal.AssetToolsHelpers.get_asset_tools()

TEX_SRC = r"D:\SektorC\Assets\Jahreszeiten\textures"
MESH_SRC = r"D:\SektorC\Assets\Jahreszeiten\meshes"

TEX_DEST = "/Game/SektorC/Textures/Sommer_v1"
MAT_SOMMER = "/Game/SektorC/Materials/Sommer_v1"
MAT_FRUEHLING = "/Game/SektorC/Materials/Fruehling_v1"
GRAS_DEST = "/Game/SektorC/Foliage/Gras_Sommer"

for d in (TEX_DEST, MAT_SOMMER, MAT_FRUEHLING, GRAS_DEST):
    if not eal.does_directory_exist(d):
        eal.make_directory(d)

# ------------------------------------------------------------------
# 1. IMPORT TEXTURES
# ------------------------------------------------------------------
tex_tasks = []
for fn in sorted(os.listdir(TEX_SRC)):
    if not fn.lower().endswith(".png"):
        continue
    task = unreal.AssetImportTask()
    task.filename = os.path.join(TEX_SRC, fn)
    task.destination_path = TEX_DEST
    task.destination_name = os.path.splitext(fn)[0]
    task.replace_existing = True
    task.automated = True
    task.save = False
    tex_tasks.append(task)

atools.import_asset_tasks(tex_tasks)

imported_tex = {}
for fn in sorted(os.listdir(TEX_SRC)):
    if not fn.lower().endswith(".png"):
        continue
    name = os.path.splitext(fn)[0]
    asset_path = f"{TEX_DEST}/{name}"
    t = eal.load_asset(asset_path)
    if not t:
        raise RuntimeError(f"Failed to load imported texture {asset_path}")
    if name.endswith("_N"):
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        t.set_editor_property("srgb", False)
    elif name.endswith("_R"):
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_GRAYSCALE)
        t.set_editor_property("srgb", False)
    else:
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT)
        t.set_editor_property("srgb", True)
        eal.save_loaded_asset(t, False)
    imported_tex[name] = t
print(f"Imported & configured {len(imported_tex)} textures.")

# ------------------------------------------------------------------
# 2. IMPORT 3D GRASS MESHES
# ------------------------------------------------------------------
mesh_tasks = []
for fn in sorted(os.listdir(MESH_SRC)):
    if not fn.lower().endswith(".fbx"):
        continue
    task = unreal.AssetImportTask()
    task.filename = os.path.join(MESH_SRC, fn)
    task.destination_path = GRAS_DEST
    task.destination_name = os.path.splitext(fn)[0]
    task.replace_existing = True
    task.automated = True
    task.save = False
    opts = unreal.FbxImportUI()
    opts.import_mesh = True
    opts.import_textures = False
    opts.import_materials = False
    opts.import_as_skeletal = False
    opts.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    sm_data = opts.static_mesh_import_data
    sm_data.combine_meshes = True
    sm_data.auto_generate_collision = False
    sm_data.vertex_color_import_option = unreal.VertexColorImportOption.REPLACE
    sm_data.convert_scene = True
    sm_data.convert_scene_unit = True
    task.options = opts
    mesh_tasks.append(task)

atools.import_asset_tasks(mesh_tasks)

imported_meshes = {}
for fn in sorted(os.listdir(MESH_SRC)):
    if not fn.lower().endswith(".fbx"):
        continue
    name = os.path.splitext(fn)[0]
    ap = f"{GRAS_DEST}/{name}"
    sm = eal.load_asset(ap)
    if not sm:
        raise RuntimeError(f"Failed to load imported mesh {ap}")
    b = sm.get_bounds()
    print(f"Imported mesh {name}: extent=({b.box_extent.x:.1f}, {b.box_extent.y:.1f}, {b.box_extent.z:.1f}) cm")
    imported_meshes[name] = sm

# ------------------------------------------------------------------
# Helper for creating/rebuilding Materials and MIs
# ------------------------------------------------------------------
def get_or_create_mat(pkg_dir, name):
    ap = f"{pkg_dir}/{name}"
    if eal.does_asset_exist(ap):
        m = eal.load_asset(ap)
        mel.delete_all_material_expressions(m)
    else:
        m = atools.create_asset(name, pkg_dir, unreal.Material, unreal.MaterialFactoryNew())
    return m

def get_or_create_mi(pkg_dir, name, parent):
    ap = f"{pkg_dir}/{name}"
    if eal.does_asset_exist(ap):
        mi = eal.load_asset(ap)
    else:
        mi = atools.create_asset(name, pkg_dir, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, parent)
    return mi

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

def add_tex_obj(mat, name, tex, x, y):
    n = add_node(mat, unreal.MaterialExpressionTextureObjectParameter, x, y)
    n.set_editor_property("parameter_name", name)
    n.set_editor_property("texture", tex)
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
# 3. MASTER: M_Landscape_Sommer_v1 (Multi-Scale Anti-Tiling + Slope Soil Blend + UnpackNormalMap)
# ------------------------------------------------------------------
m_land = get_or_create_mat(MAT_SOMMER, "M_Landscape_Sommer_v1")
m_land.set_editor_property("used_with_static_lighting", True)

wp = add_node(m_land, unreal.MaterialExpressionWorldPosition, -1200, -200)
vn = add_node(m_land, unreal.MaterialExpressionVertexNormalWS, -1200, 0)
t_d = add_tex_obj(m_land, "DiffuseTex", imported_tex["T_Wiese_Sommer_D"], -1200, 180)
t_n = add_tex_obj(m_land, "NormalTex", imported_tex["T_Wiese_Sommer_N"], -1200, 340)
t_r = add_tex_obj(m_land, "RoughnessTex", imported_tex["T_Wiese_Sommer_R"], -1200, 500)
p_tint = add_vec(m_land, "Tint", (1.0, 1.0, 1.0, 1.0), -1200, 660)
p_det = add_scalar(m_land, "DetailScaleCm", 280.0, -1200, 820)
p_mac = add_scalar(m_land, "MacroScaleCm", 1450.0, -1200, 920)
p_rmul = add_scalar(m_land, "RoughnessMul", 1.0, -1200, 1020)

land_bc_code = """
float2 uv1 = WP.xy / max(DetailScale, 10.0);
float2 rotXY = float2(WP.x * 0.7986 - WP.y * 0.6018, WP.x * 0.6018 + WP.y * 0.7986);
float2 uv2 = rotXY / max(MacroScale, 50.0);
float3 c1 = Texture2DSample(DiffTex, DiffTexSampler, uv1).rgb;
float3 c2 = Texture2DSample(DiffTex, DiffTexSampler, uv2).rgb;
float w = 0.5 + 0.5 * sin(WP.x * 0.00045 + WP.y * 0.00037) * cos(WP.x * 0.00029 - WP.y * 0.00051);
float3 grass = lerp(c1, c2, 0.35 + 0.25 * w) * Tint.rgb;
// Subtle large-scale meadow richness variation (prevents flat look from distance)
float macroMod = 0.90 + 0.20 * (0.5 + 0.5 * sin(WP.x * 0.00018) * cos(WP.y * 0.00021));
grass *= macroMod;
// Steep embankment soil/earth blend
float slope = saturate((0.82 - VN.z) * 3.8);
float3 soil = float3(0.18, 0.14, 0.10) * (0.85 + 0.3 * c1.r);
return lerp(grass, soil, slope * 0.75);
"""
c_lbc = make_custom(
    m_land, "LandscapeBaseColor", unreal.CustomMaterialOutputType.CMOT_FLOAT3, land_bc_code,
    [("WP", wp, ""), ("VN", vn, ""), ("DiffTex", t_d, ""), ("Tint", p_tint, ""), ("DetailScale", p_det, ""), ("MacroScale", p_mac, "")],
    -500, -100
)

land_n_code = """
float2 uv1 = WP.xy / max(DetailScale, 10.0);
float2 rotXY = float2(WP.x * 0.7986 - WP.y * 0.6018, WP.x * 0.6018 + WP.y * 0.7986);
float2 uv2 = rotXY / max(MacroScale, 50.0);
float3 n1 = UnpackNormalMap(Texture2DSample(NormTex, NormTexSampler, uv1));
float3 n2 = UnpackNormalMap(Texture2DSample(NormTex, NormTexSampler, uv2));
return normalize(lerp(n1, n2, 0.35));
"""
c_ln = make_custom(
    m_land, "LandscapeNormal", unreal.CustomMaterialOutputType.CMOT_FLOAT3, land_n_code,
    [("WP", wp, ""), ("NormTex", t_n, ""), ("DetailScale", p_det, ""), ("MacroScale", p_mac, "")],
    -500, 220
)

land_r_code = """
float2 uv1 = WP.xy / max(DetailScale, 10.0);
float r = Texture2DSample(RoughTex, RoughTexSampler, uv1).r * RoughMul;
return saturate(r);
"""
c_lr = make_custom(
    m_land, "LandscapeRough", unreal.CustomMaterialOutputType.CMOT_FLOAT1, land_r_code,
    [("WP", wp, ""), ("RoughTex", t_r, ""), ("DetailScale", p_det, ""), ("RoughMul", p_rmul, "")],
    -500, 480
)

mel.connect_material_property(c_lbc, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(c_ln, "", unreal.MaterialProperty.MP_NORMAL)
mel.connect_material_property(c_lr, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.recompile_material(m_land)
eal.save_loaded_asset(m_land, False)

mi_land_sommer = get_or_create_mi(MAT_SOMMER, "MI_Landscape_Sommer_v1", m_land)
mel.set_material_instance_texture_parameter_value(mi_land_sommer, "DiffuseTex", imported_tex["T_Wiese_Sommer_D"])
mel.set_material_instance_texture_parameter_value(mi_land_sommer, "NormalTex", imported_tex["T_Wiese_Sommer_N"])
mel.set_material_instance_texture_parameter_value(mi_land_sommer, "RoughnessTex", imported_tex["T_Wiese_Sommer_R"])
mel.set_material_instance_vector_parameter_value(mi_land_sommer, "Tint", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
eal.save_loaded_asset(mi_land_sommer, False)

mi_land_frueh = get_or_create_mi(MAT_FRUEHLING, "MI_Landscape_Fruehling_v1", m_land)
mel.set_material_instance_texture_parameter_value(mi_land_frueh, "DiffuseTex", imported_tex["T_Wiese_Fruehling_D"])
mel.set_material_instance_texture_parameter_value(mi_land_frueh, "NormalTex", imported_tex["T_Wiese_Fruehling_N"])
mel.set_material_instance_texture_parameter_value(mi_land_frueh, "RoughnessTex", imported_tex["T_Wiese_Fruehling_R"])
mel.set_material_instance_vector_parameter_value(mi_land_frueh, "Tint", unreal.LinearColor(1.04, 1.06, 0.98, 1.0))
mel.set_material_instance_scalar_parameter_value(mi_land_frueh, "RoughnessMul", 0.92)
eal.save_loaded_asset(mi_land_frueh, False)
print("Built M_Landscape_Sommer_v1 + Sommer/Fruehling MIs.")

# ------------------------------------------------------------------
# 4. MASTER: M_Gras_Sommer_3D (TwoSidedFoliage, VertexColor RGB+A, Gentle Wind WPO)
# ------------------------------------------------------------------
m_gras = get_or_create_mat(MAT_SOMMER, "M_Gras_Sommer_3D")
m_gras.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
m_gras.set_editor_property("two_sided", True)
m_gras.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
m_gras.set_editor_property("used_with_instanced_static_meshes", True)

g_vc = add_node(m_gras, unreal.MaterialExpressionVertexColor, -1100, -100)
g_wp = add_node(m_gras, unreal.MaterialExpressionWorldPosition, -1100, 120)
g_tm = add_node(m_gras, unreal.MaterialExpressionTime, -1100, 280)
g_tint = add_vec(m_gras, "GrassTint", (0.95, 1.02, 0.85, 1.0), -1100, 420)
g_sss  = add_vec(m_gras, "SubsurfaceTint", (0.42, 0.62, 0.14, 1.0), -1100, 580)
g_wind = add_scalar(m_gras, "WindStrength", 4.5, -1100, 740)
g_wspd = add_scalar(m_gras, "WindSpeed", 1.8, -1100, 840)
g_rgh  = add_scalar(m_gras, "Roughness", 0.62, -1100, 940)

gras_bc_code = """
// Preserve crisp flower petal colors (where R > 0.65 & G > 0.55) while tinting grass blades
float isFlower = saturate((VC.r + VC.g - 1.15) * 4.0);
float macroVar = 0.86 + 0.28 * (0.5 + 0.5 * sin(WP.x * 0.0019 + WP.y * 0.0013) * cos(WP.x * 0.0011 - WP.y * 0.0023));
float3 grassCol = VC.rgb * Tint.rgb * macroVar;
return lerp(grassCol, VC.rgb * 1.05, isFlower);
"""
c_gbc = make_custom(
    m_gras, "GrassBaseColor", unreal.CustomMaterialOutputType.CMOT_FLOAT3, gras_bc_code,
    [("VC", g_vc, ""), ("WP", g_wp, ""), ("Tint", g_tint, "")], -450, -100
)

gras_sss_code = """
float isFlower = saturate((VC.r + VC.g - 1.15) * 4.0);
return lerp(VC.rgb * SSSTint.rgb, VC.rgb * 0.55, isFlower);
"""
c_gsss = make_custom(
    m_gras, "GrassSSS", unreal.CustomMaterialOutputType.CMOT_FLOAT3, gras_sss_code,
    [("VC", g_vc, ""), ("SSSTint", g_sss, "")], -450, 140
)

gras_wpo_code = """
// VertexColor.A = normalized height (0 at root, 1 at tip); roots stay 100% locked!
float h = saturate(VCA);
float bend = h * h;
float phase = T * WSpd + WP.x * 0.0065 + WP.y * 0.0048;
float gust  = 0.65 + 0.35 * sin(T * 0.45 + WP.x * 0.0012 - WP.y * 0.0009);
float swayX = sin(phase) * WStr * gust * bend;
float swayY = cos(phase * 0.77 + 1.1) * WStr * 0.55 * gust * bend;
return float3(swayX, swayY, -abs(swayX) * 0.12);
"""
c_gwpo = make_custom(
    m_gras, "GrassWindWPO", unreal.CustomMaterialOutputType.CMOT_FLOAT3, gras_wpo_code,
    [("VCA", g_vc, "A"), ("WP", g_wp, ""), ("T", g_tm, ""), ("WStr", g_wind, ""), ("WSpd", g_wspd, "")],
    -450, 380
)

mel.connect_material_property(c_gbc, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(c_gsss, "", unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
mel.connect_material_property(g_rgh, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(c_gwpo, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
mel.recompile_material(m_gras)
eal.save_loaded_asset(m_gras, False)

mi_gras_sommer = get_or_create_mi(MAT_SOMMER, "MI_Gras_Sommer", m_gras)
mel.set_material_instance_vector_parameter_value(mi_gras_sommer, "GrassTint", unreal.LinearColor(0.92, 0.98, 0.80, 1.0))
mel.set_material_instance_vector_parameter_value(mi_gras_sommer, "SubsurfaceTint", unreal.LinearColor(0.45, 0.65, 0.15, 1.0))
mel.set_material_instance_scalar_parameter_value(mi_gras_sommer, "WindStrength", 4.5)
eal.save_loaded_asset(mi_gras_sommer, False)

mi_gras_wild_sommer = get_or_create_mi(MAT_SOMMER, "MI_Gras_Wildblumen", m_gras)
mel.set_material_instance_vector_parameter_value(mi_gras_wild_sommer, "GrassTint", unreal.LinearColor(0.95, 1.02, 0.82, 1.0))
mel.set_material_instance_scalar_parameter_value(mi_gras_wild_sommer, "WindStrength", 5.0)
eal.save_loaded_asset(mi_gras_wild_sommer, False)

mi_gras_frueh = get_or_create_mi(MAT_FRUEHLING, "MI_Gras_Fruehling", m_gras)
mel.set_material_instance_vector_parameter_value(mi_gras_frueh, "GrassTint", unreal.LinearColor(1.05, 1.18, 0.82, 1.0))
mel.set_material_instance_vector_parameter_value(mi_gras_frueh, "SubsurfaceTint", unreal.LinearColor(0.55, 0.80, 0.18, 1.0))
mel.set_material_instance_scalar_parameter_value(mi_gras_frueh, "WindStrength", 5.2)
eal.save_loaded_asset(mi_gras_frueh, False)

mi_gras_wild_frueh = get_or_create_mi(MAT_FRUEHLING, "MI_Gras_Wildblumen_Fruehling", m_gras)
mel.set_material_instance_vector_parameter_value(mi_gras_wild_frueh, "GrassTint", unreal.LinearColor(1.06, 1.20, 0.84, 1.0))
mel.set_material_instance_scalar_parameter_value(mi_gras_wild_frueh, "WindStrength", 5.5)
eal.save_loaded_asset(mi_gras_wild_frueh, False)

# Assign default materials to the 3 imported grass meshes
imported_meshes["SM_Gras_Bueschel_Kurz"].set_material(0, mi_gras_sommer)
imported_meshes["SM_Gras_Bueschel_Hoch"].set_material(0, mi_gras_sommer)
imported_meshes["SM_Gras_Wildblumen"].set_material(0, mi_gras_wild_sommer)
for sm in imported_meshes.values():
    eal.save_loaded_asset(sm, False)
print("Built M_Gras_Sommer_3D + Sommer/Fruehling MIs & assigned to 3D grass meshes.")

# ------------------------------------------------------------------
# 5. MASTER: M_Fahrbahn_Sommer_v1 & M_Buergersteig_Sommer_v1 (World-Aligned XY, Zero Snow)
# ------------------------------------------------------------------
def build_world_surface_master(name, diff_t, norm_t, rough_t, def_scale=350.0, def_tint=(1,1,1,1), def_rmul=0.88):
    m = get_or_create_mat(MAT_SOMMER, name)
    m.set_editor_property("used_with_static_lighting", True)
    wp_n = add_node(m, unreal.MaterialExpressionWorldPosition, -1100, -150)
    td = add_tex_obj(m, "DiffuseTex", diff_t, -1100, 40)
    tn = add_tex_obj(m, "NormalTex", norm_t, -1100, 200)
    tr = add_tex_obj(m, "RoughnessTex", rough_t, -1100, 360)
    pt = add_vec(m, "Tint", def_tint, -1100, 520)
    ps = add_scalar(m, "TileScaleCm", def_scale, -1100, 680)
    pr = add_scalar(m, "RoughnessMul", def_rmul, -1100, 780)

    bc_code = """
float2 uv1 = WP.xy / max(ScaleCm, 10.0);
float2 uv2 = float2(WP.x * 0.866 - WP.y * 0.5, WP.x * 0.5 + WP.y * 0.866) / max(ScaleCm * 3.7, 50.0);
float3 c1 = Texture2DSample(DiffTex, DiffTexSampler, uv1).rgb;
float3 c2 = Texture2DSample(DiffTex, DiffTexSampler, uv2).rgb;
return lerp(c1, c2, 0.25) * Tint.rgb;
"""
    n_code = """
float2 uv1 = WP.xy / max(ScaleCm, 10.0);
return UnpackNormalMap(Texture2DSample(NormTex, NormTexSampler, uv1));
"""
    r_code = """
float2 uv1 = WP.xy / max(ScaleCm, 10.0);
return saturate(Texture2DSample(RoughTex, RoughTexSampler, uv1).r * RoughMul);
"""
    c1 = make_custom(m, "SurfBC", unreal.CustomMaterialOutputType.CMOT_FLOAT3, bc_code,
                     [("WP", wp_n, ""), ("DiffTex", td, ""), ("Tint", pt, ""), ("ScaleCm", ps, "")], -450, -100)
    c2 = make_custom(m, "SurfN", unreal.CustomMaterialOutputType.CMOT_FLOAT3, n_code,
                     [("WP", wp_n, ""), ("NormTex", tn, ""), ("ScaleCm", ps, "")], -450, 160)
    c3 = make_custom(m, "SurfR", unreal.CustomMaterialOutputType.CMOT_FLOAT1, r_code,
                     [("WP", wp_n, ""), ("RoughTex", tr, ""), ("ScaleCm", ps, ""), ("RoughMul", pr, "")], -450, 380)
    mel.connect_material_property(c1, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(c2, "", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(c3, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    eal.save_loaded_asset(m, False)
    return m

m_fahr = build_world_surface_master("M_Fahrbahn_Sommer_v1", imported_tex["T_Asphalt_Sommer_D"], imported_tex["T_Asphalt_Sommer_N"], imported_tex["T_Asphalt_Sommer_R"], 380.0, (0.95,0.96,0.98,1.0), 0.90)
m_buerg = build_world_surface_master("M_Buergersteig_Sommer_v1", imported_tex["T_Gehweg_Sommer_D"], imported_tex["T_Gehweg_Sommer_N"], imported_tex["T_Gehweg_Sommer_R"], 240.0, (0.96,0.95,0.92,1.0), 0.92)

def make_surf_mi(pkg, name, parent, tint, scale, rmul):
    mi = get_or_create_mi(pkg, name, parent)
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint))
    mel.set_material_instance_scalar_parameter_value(mi, "TileScaleCm", scale)
    mel.set_material_instance_scalar_parameter_value(mi, "RoughnessMul", rmul)
    eal.save_loaded_asset(mi, False)
    return mi

make_surf_mi(MAT_SOMMER, "MI_Fahrbahn_Haupt_Sommer", m_fahr, (0.92, 0.93, 0.96, 1.0), 380.0, 0.90)
make_surf_mi(MAT_SOMMER, "MI_Fahrbahn_Neben_Sommer", m_fahr, (1.06, 1.06, 1.04, 1.0), 340.0, 0.94)
make_surf_mi(MAT_SOMMER, "MI_Fahrbahn_Kopfstein_Sommer", m_buerg, (0.76, 0.74, 0.70, 1.0), 115.0, 0.84)
make_surf_mi(MAT_SOMMER, "MI_Buergersteig_Sommer", m_buerg, (0.98, 0.96, 0.92, 1.0), 240.0, 0.92)
make_surf_mi(MAT_SOMMER, "MI_Bordstein_Sommer", m_buerg, (0.78, 0.79, 0.80, 1.0), 140.0, 0.86)

make_surf_mi(MAT_FRUEHLING, "MI_Fahrbahn_Haupt_Fruehling", m_fahr, (0.84, 0.86, 0.90, 1.0), 380.0, 0.72)
make_surf_mi(MAT_FRUEHLING, "MI_Fahrbahn_Neben_Fruehling", m_fahr, (0.96, 0.97, 0.98, 1.0), 340.0, 0.78)
make_surf_mi(MAT_FRUEHLING, "MI_Fahrbahn_Kopfstein_Fruehling", m_buerg, (0.70, 0.69, 0.67, 1.0), 115.0, 0.68)
make_surf_mi(MAT_FRUEHLING, "MI_Buergersteig_Fruehling", m_buerg, (0.92, 0.91, 0.89, 1.0), 240.0, 0.78)
make_surf_mi(MAT_FRUEHLING, "MI_Bordstein_Fruehling", m_buerg, (0.74, 0.75, 0.77, 1.0), 140.0, 0.76)
print("Built Road, Sidewalk & Curb Sommer/Fruehling materials.")

# ------------------------------------------------------------------
# 6. MASTER: M_Gebaeude_Sommer_v1 (Clean dry facades, NO wet slush, preserves all 16 Tints)
# ------------------------------------------------------------------
ar = unreal.AssetRegistryHelpers.get_asset_registry()
def find_tex(short_name):
    for a in ar.get_assets_by_path("/Game/SektorC", recursive=True):
        if str(a.asset_name) == short_name:
            return eal.load_asset(str(a.package_name))
    return None

t_plaster_d = find_tex("T_PBR_plaster_diff") or imported_tex["T_Gehweg_Sommer_D"]
t_plaster_n = find_tex("T_PBR_plaster_nor_dx") or imported_tex["T_Gehweg_Sommer_N"]
t_plaster_r = find_tex("T_PBR_plaster_rough") or imported_tex["T_Gehweg_Sommer_R"]
t_stone_d   = find_tex("T_PBR_stone_plinth_diff") or t_plaster_d
t_stone_n   = find_tex("T_PBR_stone_plinth_nor_dx") or t_plaster_n
t_stone_r   = find_tex("T_PBR_stone_plinth_rough") or t_plaster_r

m_geb = get_or_create_mat(MAT_SOMMER, "M_Gebaeude_Sommer_v1")
m_geb.set_editor_property("used_with_static_lighting", True)
g_wp2 = add_node(m_geb, unreal.MaterialExpressionWorldPosition, -1100, -180)
g_vn2 = add_node(m_geb, unreal.MaterialExpressionVertexNormalWS, -1100, -20)
g_td  = add_tex_obj(m_geb, "BaseColorTex", t_plaster_d, -1100, 140)
g_tn  = add_tex_obj(m_geb, "NormalTex", t_plaster_n, -1100, 300)
g_tr  = add_tex_obj(m_geb, "RoughnessTex", t_plaster_r, -1100, 460)
g_pt  = add_vec(m_geb, "Tint", (0.90, 0.86, 0.78, 1.0), -1100, 620)
g_uvs = add_scalar(m_geb, "UVScale", 0.35, -1100, 780)
g_rm  = add_scalar(m_geb, "RoughnessMul", 0.90, -1100, 880)

geb_bc_code = """
// Clean dry triplanar mapping (no UV stretching on any building, zero winter slush!)
float sc = max(UVScale, 0.05) * 0.0045;
float3 an = abs(VN);
float2 uv = (an.x > an.y && an.x > an.z) ? WP.yz * sc : ((an.y > an.z) ? WP.xz * sc : WP.xy * sc);
float3 tex = Texture2DSample(DiffTex, DiffTexSampler, uv).rgb;
// Subtle per-building warm variation
float var = 0.93 + 0.14 * (0.5 + 0.5 * sin(WP.x * 0.0017 + WP.y * 0.0013));
return tex * Tint.rgb * var;
"""
geb_n_code = """
float sc = max(UVScale, 0.05) * 0.0045;
float3 an = abs(VN);
float2 uv = (an.x > an.y && an.x > an.z) ? WP.yz * sc : ((an.y > an.z) ? WP.xz * sc : WP.xy * sc);
return UnpackNormalMap(Texture2DSample(NormTex, NormTexSampler, uv));
"""
geb_r_code = """
float sc = max(UVScale, 0.05) * 0.0045;
float3 an = abs(VN);
float2 uv = (an.x > an.y && an.x > an.z) ? WP.yz * sc : ((an.y > an.z) ? WP.xz * sc : WP.xy * sc);
return saturate(Texture2DSample(RoughTex, RoughTexSampler, uv).r * RoughMul);
"""
c_gb1 = make_custom(m_geb, "GebBC", unreal.CustomMaterialOutputType.CMOT_FLOAT3, geb_bc_code,
                    [("WP", g_wp2, ""), ("VN", g_vn2, ""), ("DiffTex", g_td, ""), ("Tint", g_pt, ""), ("UVScale", g_uvs, "")], -450, -100)
c_gb2 = make_custom(m_geb, "GebN", unreal.CustomMaterialOutputType.CMOT_FLOAT3, geb_n_code,
                    [("WP", g_wp2, ""), ("VN", g_vn2, ""), ("NormTex", g_tn, ""), ("UVScale", g_uvs, "")], -450, 160)
c_gb3 = make_custom(m_geb, "GebR", unreal.CustomMaterialOutputType.CMOT_FLOAT1, geb_r_code,
                    [("WP", g_wp2, ""), ("VN", g_vn2, ""), ("RoughTex", g_tr, ""), ("UVScale", g_uvs, ""), ("RoughMul", g_rm, "")], -450, 380)
mel.connect_material_property(c_gb1, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(c_gb2, "", unreal.MaterialProperty.MP_NORMAL)
mel.connect_material_property(c_gb3, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.recompile_material(m_geb)
eal.save_loaded_asset(m_geb, False)

# Build all 16 Sommer facade MIs matching the 16 WetBase MIs
facade_specs = [
    ("MI_Geb6_Klinker_Rot_Sommer",       (0.78, 0.30, 0.22, 1.0), 0.68, 0.88, True),
    ("MI_Geb6_Putz_Altrosa_Sommer",      (0.88, 0.66, 0.62, 1.0), 0.32, 0.92, False),
    ("MI_Geb6_Putz_Creme_Sommer",        (0.96, 0.91, 0.80, 1.0), 0.32, 0.92, False),
    ("MI_Geb6_Putz_Ocker_Sommer",        (0.92, 0.74, 0.44, 1.0), 0.32, 0.92, False),
    ("MI_Geb6_Putz_Salbei_Sommer",       (0.68, 0.76, 0.60, 1.0), 0.32, 0.92, False),
    ("MI_Geb6_Putz_Steingrau_Sommer",    (0.72, 0.72, 0.70, 1.0), 0.32, 0.92, False),
    ("MI_Geb6_Putz_Terrakotta_Sommer",   (0.86, 0.46, 0.34, 1.0), 0.32, 0.92, False),
    ("MI_Geb6_Putz_Weiss_Sommer",        (0.98, 0.97, 0.94, 1.0), 0.32, 0.90, False),
    ("MI_Geb6_Sandstein_Kirche_Sommer",  (0.94, 0.82, 0.64, 1.0), 0.38, 0.90, True),
    ("MI_Geb6_Sockel_Porphyr_Sommer",    (0.68, 0.42, 0.38, 1.0), 0.45, 0.92, True),
    ("MI_Geb6_Sockel_Sandstein_Sommer",  (0.84, 0.80, 0.72, 1.0), 0.45, 0.92, True),
    ("MI_Netto_Putz_Sommer",             (0.89, 0.88, 0.85, 1.0), 0.60, 0.85, False),
    ("MI_Netto_Sockel_Sommer",           (0.36, 0.37, 0.39, 1.0), 0.70, 0.88, True),
    ("MI_Schule_Putz_Sommer",            (0.88, 0.82, 0.67, 1.0), 0.60, 0.85, False),
    ("MI_Schule_Rustika_Sommer",         (0.76, 0.70, 0.56, 1.0), 0.70, 0.88, True),
    ("MI_Schule_Sandstein_Sommer",       (0.82, 0.77, 0.64, 1.0), 0.80, 0.85, True),
]
for name, tint, uvs, rm, is_stone in facade_specs:
    mi = get_or_create_mi(MAT_SOMMER, name, m_geb)
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint))
    mel.set_material_instance_scalar_parameter_value(mi, "UVScale", uvs)
    mel.set_material_instance_scalar_parameter_value(mi, "RoughnessMul", rm)
    if is_stone:
        mel.set_material_instance_texture_parameter_value(mi, "BaseColorTex", t_stone_d)
        mel.set_material_instance_texture_parameter_value(mi, "NormalTex", t_stone_n)
        mel.set_material_instance_texture_parameter_value(mi, "RoughnessTex", t_stone_r)
    eal.save_loaded_asset(mi, False)
print("Built M_Gebaeude_Sommer_v1 + 16 dry Sommer facade MIs.")

# ------------------------------------------------------------------
# 7. MASTER: M_Dach_Sommer_v1 (Snow-free German roof tiles / slate)
# ------------------------------------------------------------------
m_dach = build_world_surface_master(
    "M_Dach_Sommer_v1",
    imported_tex["T_Dach_Sommer_D"],
    imported_tex["T_Dach_Sommer_N"],
    imported_tex["T_Dach_Sommer_R"],
    260.0, (0.68, 0.28, 0.20, 1.0), 0.80
)
roof_specs = [
    ("MI_Dach_Ziegel_Rot_Sommer",      (0.78, 0.27, 0.18, 1.0), 240.0, 0.80),
    ("MI_Dach_Ziegel_Braun_Sommer",    (0.48, 0.26, 0.18, 1.0), 240.0, 0.82),
    ("MI_Dach_Schiefer_Sommer",        (0.24, 0.26, 0.30, 1.0), 210.0, 0.68),
    ("MI_Dach_Flach_Bitumen_Sommer",   (0.32, 0.33, 0.35, 1.0), 340.0, 0.90),
    ("MI_Netto_Flachdach_Sommer",      (0.24, 0.25, 0.27, 1.0), 320.0, 0.88),
    ("MI_Schule_Dach_Schiefer_Sommer", (0.25, 0.26, 0.30, 1.0), 200.0, 0.70),
]
for name, tint, sc, rm in roof_specs:
    make_surf_mi(MAT_SOMMER, name, m_dach, tint, sc, rm)
print("Built M_Dach_Sommer_v1 + 6 snow-free roof MIs.")

# ------------------------------------------------------------------
# 8. MASTER: M_Fenster_Sommer_v1 (Clear reflective summer glass + warm night glow)
# ------------------------------------------------------------------
m_fen = get_or_create_mat(MAT_SOMMER, "M_Fenster_Sommer_v1")
m_fen.set_editor_property("used_with_static_lighting", True)
f_bc = add_vec(m_fen, "GlassTint", (0.06, 0.10, 0.14, 1.0), -600, -150)
f_mt = add_scalar(m_fen, "Metallic", 0.18, -600, 10)
f_rg = add_scalar(m_fen, "Roughness", 0.06, -600, 100)
f_sp = add_scalar(m_fen, "Specular", 0.90, -600, 190)
f_wp = add_node(m_fen, unreal.MaterialExpressionWorldPosition, -900, 320)
f_em_col = add_vec(m_fen, "NightGlowColor", (1.0, 0.74, 0.38, 1.0), -900, 440)
f_em_str = add_scalar(m_fen, "NightGlowStrength", 0.0, -900, 600)

fen_em_code = """
float cell = frac(sin(floor(WP.x * 0.005) * 12.9898 + floor(WP.y * 0.005) * 78.233 + floor(WP.z * 0.0033) * 37.719) * 43758.5453);
float lit = step(0.45, cell);
return GlowCol.rgb * GlowStr * lit;
"""
c_fem = make_custom(m_fen, "WinEmissive", unreal.CustomMaterialOutputType.CMOT_FLOAT3, fen_em_code,
                    [("WP", f_wp, ""), ("GlowCol", f_em_col, ""), ("GlowStr", f_em_str, "")], -400, 360)
mel.connect_material_property(f_bc, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(f_mt, "", unreal.MaterialProperty.MP_METALLIC)
mel.connect_material_property(f_rg, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(f_sp, "", unreal.MaterialProperty.MP_SPECULAR)
mel.connect_material_property(c_fem, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
mel.recompile_material(m_fen)
eal.save_loaded_asset(m_fen, False)
print("Built M_Fenster_Sommer_v1.")

# ------------------------------------------------------------------
# 9. MASTER: M_Wasser_Sommer_v1 (Clear gently rippling summer water, zero ice!)
# ------------------------------------------------------------------
m_wat = get_or_create_mat(MAT_SOMMER, "M_Wasser_Sommer_v1")
m_wat.set_editor_property("used_with_static_lighting", True)
w_wp = add_node(m_wat, unreal.MaterialExpressionWorldPosition, -950, -100)
w_tm = add_node(m_wat, unreal.MaterialExpressionTime, -950, 80)
w_bc = add_vec(m_wat, "WaterColor", (0.03, 0.14, 0.16, 1.0), -950, 220)
w_rg = add_scalar(m_wat, "Roughness", 0.08, -950, 380)
w_sp = add_scalar(m_wat, "Specular", 0.90, -950, 480)

wat_n_code = """
float2 p = WP.xy * 0.018;
float w1 = sin(p.x * 1.4 + p.y * 0.8 + T * 1.35);
float w2 = cos(p.x * 0.9 - p.y * 1.7 + T * 1.05);
float w3 = sin(p.x * 3.1 + p.y * 2.6 - T * 2.10) * 0.4;
float nx = (w1 * 0.045 + w3 * 0.025);
float ny = (w2 * 0.045 - w3 * 0.025);
return normalize(float3(nx, ny, 1.0));
"""
c_wn = make_custom(m_wat, "WaterRipples", unreal.CustomMaterialOutputType.CMOT_FLOAT3, wat_n_code,
                   [("WP", w_wp, ""), ("T", w_tm, "")], -420, 40)
mel.connect_material_property(w_bc, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(c_wn, "", unreal.MaterialProperty.MP_NORMAL)
mel.connect_material_property(w_rg, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(w_sp, "", unreal.MaterialProperty.MP_SPECULAR)
mel.recompile_material(m_wat)
eal.save_loaded_asset(m_wat, False)
print("Built M_Wasser_Sommer_v1.")

print("ALL_MATERIALS_AND_ASSETS_READY")

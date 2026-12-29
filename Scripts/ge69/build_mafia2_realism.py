
import unreal, os, json, math, time

t0 = time.time()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()

DEST_TEX = "/Game/SektorC/Textures/Winter_v2"
DEST_MAT = "/Game/SektorC/Materials/Winter_v2"
DEST_REQ = "/Game/SektorC/Requisiten/Winter_v2"

SRC_TEX_DIR  = r"D:\SektorC\Assets\Winter_v2\Textures"
SRC_MESH_DIR = r"D:\SektorC\Assets\Winter_v2\Meshes"
CURB_JSON    = r"D:\SektorC\Scripts\ge69\curb_candidates.json"

# ==============================================================================
# HELPERS
# ==============================================================================
def create_or_reset_material(pkg_path, mat_name):
    full = f"{pkg_path}/{mat_name}"
    if eal.does_asset_exist(full):
        mat = unreal.load_asset(full)
        mel.delete_all_material_expressions(mat)
    else:
        fac = unreal.MaterialFactoryNew()
        mat = at.create_asset(mat_name, pkg_path, unreal.Material, fac)
    return mat

def create_or_load_mi(pkg_path, mi_name, parent_mat):
    full = f"{pkg_path}/{mi_name}"
    if eal.does_asset_exist(full):
        mi = unreal.load_asset(full)
    else:
        fac = unreal.MaterialInstanceConstantFactoryNew()
        mi = at.create_asset(mi_name, pkg_path, unreal.MaterialInstanceConstant, fac)
    mel.set_material_instance_parent(mi, parent_mat)
    return mi

def make_custom(mat, desc, out_type, code, input_names, x, y):
    c = mel.create_material_expression(mat, unreal.MaterialExpressionCustom, x, y)
    c.set_editor_property("description", desc)
    c.set_editor_property("output_type", out_type)
    c.set_editor_property("code", code.strip())
    ins = []
    for nm in input_names:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", nm)
        ins.append(ci)
    c.set_editor_property("inputs", ins)
    return c

def make_scalar(mat, name, val, x, y):
    n = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, x, y)
    n.set_editor_property("parameter_name", name)
    n.set_editor_property("default_value", float(val))
    return n

def make_vector(mat, name, rgba, x, y):
    n = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, x, y)
    n.set_editor_property("parameter_name", name)
    n.set_editor_property("default_value", unreal.LinearColor(*rgba))
    return n

def make_tex_obj(mat, tex, sampler_type, x, y):
    n = mel.create_material_expression(mat, unreal.MaterialExpressionTextureObject, x, y)
    n.set_editor_property("texture", tex)
    n.set_editor_property("sampler_type", sampler_type)
    return n

def make_tex_obj_param(mat, name, tex, sampler_type, x, y):
    n = mel.create_material_expression(mat, unreal.MaterialExpressionTextureObjectParameter, x, y)
    n.set_editor_property("parameter_name", name)
    n.set_editor_property("texture", tex)
    n.set_editor_property("sampler_type", sampler_type)
    return n

def make_mask(mat, r, g, b, a, x, y):
    m = mel.create_material_expression(mat, unreal.MaterialExpressionComponentMask, x, y)
    m.set_editor_property("r", r)
    m.set_editor_property("g", g)
    m.set_editor_property("b", b)
    m.set_editor_property("a", a)
    return m

# ==============================================================================
# 0. IMPORT NEW TEXTURES & SNOWBANK MESHES
# ==============================================================================
tex_tasks = []
for tname in ["T_TerrainHeight_1009", "T_RoadEdgeDist_2048"]:
    task = unreal.AssetImportTask()
    task.filename = os.path.join(SRC_TEX_DIR, tname + ".png")
    task.destination_path = DEST_TEX
    task.destination_name = tname
    task.replace_existing = True
    task.automated = True
    task.save = False
    tex_tasks.append(task)
at.import_asset_tasks(tex_tasks)

t_height = unreal.load_asset(f"{DEST_TEX}/T_TerrainHeight_1009")
t_roaddist = unreal.load_asset(f"{DEST_TEX}/T_RoadEdgeDist_2048")
for tx in (t_height, t_roaddist):
    assert tx is not None, "Failed to import Winter_v2 mask texture"
    tx.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_GRAYSCALE)
    tx.set_editor_property("srgb", False)
    tx.set_editor_property("address_x", unreal.TextureAddress.TA_CLAMP)
    tx.set_editor_property("address_y", unreal.TextureAddress.TA_CLAMP)
    tx.modify()
    eal.save_loaded_asset(tx, False)

# Import snowbank FBXs
mesh_tasks = []
for mname in ["SM_Schneewall_Bordstein_A", "SM_Schneewall_Bordstein_B"]:
    task = unreal.AssetImportTask()
    task.filename = os.path.join(SRC_MESH_DIR, mname + ".fbx")
    task.destination_path = DEST_REQ
    task.destination_name = mname
    task.replace_existing = True
    task.automated = True
    task.save = False
    opts = unreal.FbxImportUI()
    opts.import_mesh = True
    opts.import_textures = False
    opts.import_materials = False
    opts.import_as_skeletal = False
    opts.static_mesh_import_data.combine_meshes = True
    opts.static_mesh_import_data.auto_generate_collision = False
    opts.static_mesh_import_data.vertex_color_import_option = unreal.VertexColorImportOption.REPLACE
    task.options = opts
    mesh_tasks.append(task)
at.import_asset_tasks(mesh_tasks)

sm_snow_a = unreal.load_asset(f"{DEST_REQ}/SM_Schneewall_Bordstein_A")
sm_snow_b = unreal.load_asset(f"{DEST_REQ}/SM_Schneewall_Bordstein_B")
assert sm_snow_a and sm_snow_b, "Failed to import snowbank meshes"
print(f"[0] Imported masks + snowbank meshes in {time.time()-t0:.1f}s")

# Load shared assets
mpc_daynight = unreal.load_asset("/Game/SektorC/Materials/MPC_DayNight")
mpc_tracks   = unreal.load_asset("/Game/SektorC/Materials/MPC_SnowTracks")
rt_tracks    = unreal.load_asset("/Game/SektorC/Materials/RT_SnowTracks")
t_snow_n     = unreal.load_asset(f"{DEST_TEX}/T_Schnee_Dick_N")
t_snow_r     = unreal.load_asset(f"{DEST_TEX}/T_Schnee_Dick_R")
t_asph_d     = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_asphalt_diff")
t_asph_n     = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_asphalt_nor_dx")
t_asph_r     = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_asphalt_rough")
t_asph_ao    = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_asphalt_ao")
t_plaster_d  = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_plaster_diff")
t_plaster_n  = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_plaster_nor_dx")
t_plaster_r  = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_plaster_rough")
t_plaster_ao = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_plaster_ao")
assert all([mpc_daynight, mpc_tracks, rt_tracks, t_snow_n, t_snow_r, t_asph_d, t_plaster_d]), "Missing core assets"

# ==============================================================================
# PILLAR 1: M_Fenster_InteriorParallax (UE5 City Sample / Mafia 2 Ray-Box Parallax)
# ==============================================================================
m_win = create_or_reset_material(DEST_MAT, "M_Fenster_InteriorParallax")
m_win.set_editor_property("two_sided", False)

wpos_w   = mel.create_material_expression(m_win, unreal.MaterialExpressionWorldPosition, -900, -200)
cam_w    = mel.create_material_expression(m_win, unreal.MaterialExpressionCameraVectorWS, -900, -80)
nrm_w    = mel.create_material_expression(m_win, unreal.MaterialExpressionVertexNormalWS, -900, 40)
mpc_dn_n = mel.create_material_expression(m_win, unreal.MaterialExpressionCollectionParameter, -900, 160)
mpc_dn_n.set_editor_property("collection", mpc_daynight)
mpc_dn_n.set_editor_property("parameter_name", "NightFactor")

p_rw     = make_scalar(m_win, "RoomWidth", 280.0, -900, 280)
p_rh     = make_scalar(m_win, "RoomHeight", 310.0, -900, 360)
p_rd     = make_scalar(m_win, "RoomDepth", 260.0, -900, 440)
p_lit    = make_scalar(m_win, "LitChance", 0.42, -900, 520)
p_emstr  = make_scalar(m_win, "EmissiveStrength", 4.5, -900, 600)
p_dayem  = make_scalar(m_win, "DayEmissiveScale", 0.04, -900, 680)
p_rough  = make_scalar(m_win, "GlassRoughness", 0.09, -900, 760)
p_frost  = make_scalar(m_win, "FrostStrength", 0.28, -900, 840)

win_emissive_code = r"""
float3 N = normalize(NrmWS);
float3 upVec = (abs(N.z) > 0.92) ? float3(1.0, 0.0, 0.0) : float3(0.0, 0.0, 1.0);
float3 T = normalize(cross(upVec, N));
float3 B = normalize(cross(N, T));

float uCoord = dot(WorldPos, T) / max(RoomWidth, 50.0);
float vCoord = WorldPos.z / max(RoomHeight, 50.0);
float wallBand = floor(dot(WorldPos, N) / 280.0);

float2 cellID = floor(float2(uCoord, vCoord));
float2 uv = frac(float2(uCoord, vCoord));

// Deterministic per-room hashes
float h1 = frac(sin(dot(float3(cellID, wallBand), float3(127.1, 311.7, 74.7))) * 43758.5453);
float h2 = frac(sin(dot(float3(cellID, wallBand), float3(269.5, 183.3, 246.1))) * 43758.5453);
float h3 = frac(sin(dot(float3(cellID, wallBand), float3(113.5, 271.9, 124.6))) * 43758.5453);
float h4 = frac(sin(dot(float3(cellID, wallBand), float3(419.2, 97.3, 353.8))) * 43758.5453);

// Ray going INTO room from camera
float3 V = -normalize(CamVecWS);
float vx = dot(V, T) / max(RoomWidth, 50.0);
float vy = dot(V, B) / max(RoomHeight, 50.0);
float vz = max(dot(V, -N), 0.08) / max(RoomDepth, 50.0);

float tx = (vx > 0.0001) ? (1.0 - uv.x) / vx : ((vx < -0.0001) ? (-uv.x / vx) : 1e5);
float ty = (vy > 0.0001) ? (1.0 - uv.y) / vy : ((vy < -0.0001) ? (-uv.y / vy) : 1e5);
float tz = 1.0 / vz;
float tHit = min(tz, min(tx, ty));
float3 hitP = saturate(float3(uv.x + vx * tHit, uv.y + vy * tHit, vz * tHit));

// Surface type: ceiling, floor, back wall, side wall
float isCeil  = step(0.985, hitP.y);
float isFloor = step(hitP.y, 0.015);
float isBack  = step(0.985, hitP.z) * (1.0 - isCeil) * (1.0 - isFloor);
float isSide  = saturate(1.0 - isCeil - isFloor - isBack);

// Interior room colors (plaster walls, warm wood floor, bright ceiling)
float3 wallTint = lerp(float3(0.76, 0.68, 0.56), float3(0.64, 0.70, 0.72), h2);
float3 ceilCol  = float3(0.92, 0.90, 0.86);
float3 floorCol = lerp(float3(0.32, 0.22, 0.14), float3(0.42, 0.30, 0.20), h3);
float3 roomCol  = ceilCol * isCeil + floorCol * isFloor + wallTint * (isBack + isSide * 0.82);

// Ceiling lamp pool & corner AO inside room
float2 lampDelta = hitP.xz - float2(0.5, 0.48);
float lampGlow = exp(-dot(lampDelta, lampDelta) * 14.0) * isCeil * 1.65;
float vertGrad = lerp(0.52, 1.15, hitP.y);
float cornerAO = smoothstep(0.0, 0.18, min(min(hitP.x, 1.0 - hitP.x), min(hitP.y, 1.0 - hitP.y)));
float backDetail = 1.0 - isBack * step(hitP.y, 0.32) * step(0.18 + h3 * 0.2, hitP.x) * step(hitP.x, 0.55 + h3 * 0.25) * 0.42;
// Framed art / shelf on back wall
float artMask = isBack * step(0.48, hitP.y) * step(hitP.y, 0.74) * step(0.32, hitP.x) * step(hitP.x, 0.68);
roomCol = lerp(roomCol, roomCol * 0.55, artMask * step(0.4, h4));

// Curtain / blinds layer just behind glass (z ~ 0.06)
float2 uvCurt = uv + float2(vx, vy) * (0.06 / max(vz, 0.001));
float hasCurtain = step(0.35, h3);
float curtEdge = 0.15 + 0.08 * h4;
float inCurt = hasCurtain * saturate(step(uvCurt.x, curtEdge) + step(1.0 - curtEdge, uvCurt.x));
float pleat = 0.78 + 0.22 * sin(uvCurt.x * 95.0);
float hasBlinds = (1.0 - hasCurtain) * step(0.55, h4);
float inBlinds = hasBlinds * step(0.68, uvCurt.y) * (0.75 + 0.25 * sin(uvCurt.y * 120.0));
float curtainAlpha = saturate(inCurt * 0.72 + inBlinds * 0.65);

// Warm night lighting color (2600K amber .. 3400K warm white, 6% cool TV glow)
float3 warmA = float3(1.00, 0.58, 0.22);
float3 warmB = float3(1.00, 0.80, 0.50);
float3 warmC = float3(0.95, 0.90, 0.78);
float3 tvCol = float3(0.48, 0.68, 1.00);
float3 lightCol = (h2 < 0.06) ? tvCol : lerp(warmA, lerp(warmB, warmC, h3), h2);

float isLit = step(1.0 - LitChance, h1);
float brightVar = lerp(0.55, 1.25, h4);
float nightVis = lerp(DayEmissiveScale, 1.0, smoothstep(0.10, 0.72, NightFactor));

// Fresnel reduces interior visibility at grazing angles (glass reflects sky instead)
float NdotV = saturate(dot(N, normalize(CamVecWS)));
float glassTrans = lerp(0.28, 1.0, pow(NdotV, 0.65));

float3 litInterior = roomCol * lightCol * (vertGrad * (0.55 + 0.45 * cornerAO) * backDetail + lampGlow);
// Curtains softly transmit warm backlight
litInterior = lerp(litInterior, lightCol * float3(0.88, 0.76, 0.62) * pleat * 0.72, curtainAlpha);

float3 unlitInterior = roomCol * float3(0.18, 0.22, 0.28) * 0.06 * (1.0 - curtainAlpha * 0.5);
float3 finalEmissive = (litInterior * isLit * brightVar * EmissiveStrength * nightVis + unlitInterior * (1.0 - isLit)) * glassTrans;
return finalEmissive;
"""

win_surface_code = r"""
float3 N = normalize(NrmWS);
float3 upVec = (abs(N.z) > 0.92) ? float3(1.0, 0.0, 0.0) : float3(0.0, 0.0, 1.0);
float3 T = normalize(cross(upVec, N));
float2 uv = frac(float2(dot(WorldPos, T) / max(RoomWidth, 50.0), WorldPos.z / max(RoomHeight, 50.0)));
float edgeDist = min(min(uv.x, 1.0 - uv.x), min(uv.y, 1.0 - uv.y));
float n1 = frac(sin(dot(floor(WorldPos.xy * 0.08), float2(12.9898, 78.233))) * 43758.5453);
float frostMask = (1.0 - smoothstep(0.0, 0.14, edgeDist)) * FrostStrength * (0.65 + 0.35 * n1);
float3 glassBase = lerp(float3(0.035, 0.055, 0.085), float3(0.65, 0.72, 0.80), frostMask * 0.55);
float roughOut = saturate(lerp(GlassRoughness, 0.36, frostMask));
return float4(glassBase, roughOut);
"""

c_win_em = make_custom(
    m_win, "InteriorParallax_Emissive", unreal.CustomMaterialOutputType.CMOT_FLOAT3, win_emissive_code,
    ["WorldPos", "CamVecWS", "NrmWS", "NightFactor", "RoomWidth", "RoomHeight", "RoomDepth", "LitChance", "EmissiveStrength", "DayEmissiveScale"],
    -200, 0
)
for inp, node in [
    ("WorldPos", wpos_w), ("CamVecWS", cam_w), ("NrmWS", nrm_w), ("NightFactor", mpc_dn_n),
    ("RoomWidth", p_rw), ("RoomHeight", p_rh), ("RoomDepth", p_rd),
    ("LitChance", p_lit), ("EmissiveStrength", p_emstr), ("DayEmissiveScale", p_dayem),
]:
    mel.connect_material_expressions(node, "", c_win_em, inp)

c_win_sf = make_custom(
    m_win, "GlassSurface", unreal.CustomMaterialOutputType.CMOT_FLOAT4, win_surface_code,
    ["WorldPos", "NrmWS", "RoomWidth", "RoomHeight", "GlassRoughness", "FrostStrength"],
    -200, 320
)
for inp, node in [
    ("WorldPos", wpos_w), ("NrmWS", nrm_w), ("RoomWidth", p_rw), ("RoomHeight", p_rh),
    ("GlassRoughness", p_rough), ("FrostStrength", p_frost),
]:
    mel.connect_material_expressions(node, "", c_win_sf, inp)

m_win_rgb = make_mask(m_win, True, True, True, False, 100, 260)
m_win_rgh = make_mask(m_win, False, False, False, True, 100, 380)
mel.connect_material_expressions(c_win_sf, "", m_win_rgb, "")
mel.connect_material_expressions(c_win_sf, "", m_win_rgh, "")

c_met = mel.create_material_expression(m_win, unreal.MaterialExpressionConstant, 100, 480)
c_met.set_editor_property("r", 0.08)
c_spec = mel.create_material_expression(m_win, unreal.MaterialExpressionConstant, 100, 560)
c_spec.set_editor_property("r", 0.95)

mel.connect_material_property(m_win_rgb, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(c_met, "", unreal.MaterialProperty.MP_METALLIC)
mel.connect_material_property(c_spec, "", unreal.MaterialProperty.MP_SPECULAR)
mel.connect_material_property(m_win_rgh, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(c_win_em, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
mel.recompile_material(m_win)
eal.save_loaded_asset(m_win, False)

# Window instances
mi_win_apt = create_or_load_mi(DEST_MAT, "MI_Fenster_Wohnung_Parallax", m_win)
mel.set_material_instance_scalar_parameter_value(mi_win_apt, "RoomWidth", 280.0)
mel.set_material_instance_scalar_parameter_value(mi_win_apt, "RoomHeight", 310.0)
mel.set_material_instance_scalar_parameter_value(mi_win_apt, "LitChance", 0.42)
mel.set_material_instance_scalar_parameter_value(mi_win_apt, "EmissiveStrength", 4.6)
mel.set_material_instance_scalar_parameter_value(mi_win_apt, "DayEmissiveScale", 0.04)
mel.update_material_instance(mi_win_apt)
eal.save_loaded_asset(mi_win_apt, False)

mi_win_schule = create_or_load_mi(DEST_MAT, "MI_Fenster_Schule_Parallax", m_win)
mel.set_material_instance_scalar_parameter_value(mi_win_schule, "RoomWidth", 340.0)
mel.set_material_instance_scalar_parameter_value(mi_win_schule, "RoomHeight", 360.0)
mel.set_material_instance_scalar_parameter_value(mi_win_schule, "LitChance", 0.36)
mel.set_material_instance_scalar_parameter_value(mi_win_schule, "EmissiveStrength", 3.8)
mel.set_material_instance_scalar_parameter_value(mi_win_schule, "DayEmissiveScale", 0.04)
mel.update_material_instance(mi_win_schule)
eal.save_loaded_asset(mi_win_schule, False)

mi_win_netto = create_or_load_mi(DEST_MAT, "MI_Fenster_Netto_Schaufenster", m_win)
mel.set_material_instance_scalar_parameter_value(mi_win_netto, "RoomWidth", 320.0)
mel.set_material_instance_scalar_parameter_value(mi_win_netto, "RoomHeight", 340.0)
mel.set_material_instance_scalar_parameter_value(mi_win_netto, "LitChance", 0.78)
mel.set_material_instance_scalar_parameter_value(mi_win_netto, "EmissiveStrength", 5.8)
mel.set_material_instance_scalar_parameter_value(mi_win_netto, "DayEmissiveScale", 0.16)
mel.update_material_instance(mi_win_netto)
eal.save_loaded_asset(mi_win_netto, False)
print(f"[1] Built M_Fenster_InteriorParallax + 3 MIs in {time.time()-t0:.1f}s")

# ==============================================================================
# PILLAR 2: M_Schneewall_Bordstein + MI_Schneewall_Bordstein
# ==============================================================================
m_sb = create_or_reset_material(DEST_MAT, "M_Schneewall_Bordstein")
m_sb.set_editor_property("tangent_space_normal", False)

wpos_sb = mel.create_material_expression(m_sb, unreal.MaterialExpressionWorldPosition, -900, -100)
nrm_sb  = mel.create_material_expression(m_sb, unreal.MaterialExpressionVertexNormalWS, -900, 20)
vcol_sb = mel.create_material_expression(m_sb, unreal.MaterialExpressionVertexColor, -900, 140)
tn_sb   = make_tex_obj(m_sb, t_snow_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -900, 280)
tr_sb   = make_tex_obj(m_sb, t_snow_r, unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE, -900, 420)
p_slush = make_scalar(m_sb, "SlushBaseStrength", 0.72, -900, 560)

sb_col_code = r"""
float2 uv1 = WorldPos.xy * 0.0045;
float2 uv2 = WorldPos.xy * 0.017;
float r1 = Texture2DSample(SnowRTex, SnowRTexSampler, uv1).r;
float r2 = Texture2DSample(SnowRTex, SnowRTexSampler, uv2).r;
float macro = saturate(0.5 * r1 + 0.5 * r2);

// VertexColor.r = clean snow (1 on top), VertexColor.g = road side (1 toward road)
float clean = saturate(VCol.r);
float roadSide = saturate(VCol.g);
float slushMask = saturate((1.0 - clean) * (0.45 + 0.75 * roadSide) * SlushStrength + (1.0 - clean) * 0.25 * (1.0 - macro));

float3 snowCol  = lerp(float3(0.84, 0.87, 0.92), float3(0.95, 0.96, 0.98), macro);
float3 slushCol = lerp(float3(0.24, 0.22, 0.20), float3(0.42, 0.40, 0.38), macro);
float3 outCol   = lerp(snowCol, slushCol, slushMask);
float  outRough = lerp(lerp(0.68, 0.86, r1), 0.38, slushMask);
return float4(outCol, outRough);
"""

sb_nrm_code = r"""
float3 N = normalize(NrmWS);
float2 uv1 = WorldPos.xy * 0.0055;
float2 uv2 = WorldPos.xy * 0.022;
float3 n1 = Texture2DSample(SnowNTex, SnowNTexSampler, uv1).xyz * 2.0 - 1.0;
float3 n2 = Texture2DSample(SnowNTex, SnowNTexSampler, uv2).xyz * 2.0 - 1.0;
float3 detail = (n1 * 0.55 + n2 * 0.28);
return normalize(N + float3(detail.x, detail.y, 0.0) * 0.48);
"""

c_sb_col = make_custom(m_sb, "SnowbankColorRough", unreal.CustomMaterialOutputType.CMOT_FLOAT4, sb_col_code,
                       ["WorldPos", "VCol", "SnowRTex", "SlushStrength"], -250, 0)
mel.connect_material_expressions(wpos_sb, "", c_sb_col, "WorldPos")
mel.connect_material_expressions(vcol_sb, "", c_sb_col, "VCol")
mel.connect_material_expressions(tr_sb, "", c_sb_col, "SnowRTex")
mel.connect_material_expressions(p_slush, "", c_sb_col, "SlushStrength")

c_sb_nrm = make_custom(m_sb, "SnowbankNormalWS", unreal.CustomMaterialOutputType.CMOT_FLOAT3, sb_nrm_code,
                       ["WorldPos", "NrmWS", "SnowNTex"], -250, 260)
mel.connect_material_expressions(wpos_sb, "", c_sb_nrm, "WorldPos")
mel.connect_material_expressions(nrm_sb, "", c_sb_nrm, "NrmWS")
mel.connect_material_expressions(tn_sb, "", c_sb_nrm, "SnowNTex")

sb_rgb = make_mask(m_sb, True, True, True, False, 60, -40)
sb_rgh = make_mask(m_sb, False, False, False, True, 60, 80)
mel.connect_material_expressions(c_sb_col, "", sb_rgb, "")
mel.connect_material_expressions(c_sb_col, "", sb_rgh, "")

mel.connect_material_property(sb_rgb, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(sb_rgh, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(c_sb_nrm, "", unreal.MaterialProperty.MP_NORMAL)
mel.recompile_material(m_sb)
eal.save_loaded_asset(m_sb, False)

mi_sb = create_or_load_mi(DEST_MAT, "MI_Schneewall_Bordstein", m_sb)
mel.set_material_instance_scalar_parameter_value(mi_sb, "SlushBaseStrength", 0.72)
mel.update_material_instance(mi_sb)
eal.save_loaded_asset(mi_sb, False)

for sm_sb in (sm_snow_a, sm_snow_b):
    sm_sb.set_material(0, mi_sb)
    sm_sb.modify()
    eal.save_loaded_asset(sm_sb, False)
print(f"[2] Built M_Schneewall_Bordstein + MI & assigned to snowbank meshes in {time.time()-t0:.1f}s")

# ==============================================================================
# PILLAR 3A: M_Fahrbahn_Winter_Mafia2 (Mafia-2 Wet Tire Tracks + Curb/Center Slush + RT_SnowTracks)
# ==============================================================================
m_road = create_or_reset_material(DEST_MAT, "M_Fahrbahn_Winter_Mafia2")
m_road.set_editor_property("tangent_space_normal", False)

wpos_r   = mel.create_material_expression(m_road, unreal.MaterialExpressionWorldPosition, -1100, -300)
cam_r    = mel.create_material_expression(m_road, unreal.MaterialExpressionCameraVectorWS, -1100, -180)
nrm_r    = mel.create_material_expression(m_road, unreal.MaterialExpressionVertexNormalWS, -1100, -60)
mpc_tr_r = mel.create_material_expression(m_road, unreal.MaterialExpressionCollectionParameter, -1100, 60)
mpc_tr_r.set_editor_property("collection", mpc_tracks)
mpc_tr_r.set_editor_property("parameter_name", "TrackOrigin")

t_rd_d   = make_tex_obj_param(m_road, "BaseColorTex", t_asph_d, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, -1100, 200)
t_rd_n   = make_tex_obj_param(m_road, "NormalTex", t_asph_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -1100, 340)
t_rd_r   = make_tex_obj_param(m_road, "RoughnessTex", t_asph_r, unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE, -1100, 480)
t_rd_sn  = make_tex_obj(m_road, t_snow_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -1100, 620)
t_rd_sr  = make_tex_obj(m_road, t_snow_r, unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE, -1100, 760)
t_rd_ed  = make_tex_obj(m_road, t_roaddist, unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE, -1100, 900)
t_rd_tr  = make_tex_obj(m_road, rt_tracks, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR, -1100, 1040)

p_r_uv   = make_scalar(m_road, "UVScale", 0.0028, -800, 300)
p_r_tint = make_vector(m_road, "Tint", (0.58, 0.59, 0.62, 1.0), -800, 420)
p_r_snow = make_scalar(m_road, "EdgeSnowAmount", 0.88, -800, 560)
p_r_ctr  = make_scalar(m_road, "CenterSlushAmount", 0.52, -800, 640)
p_r_wet  = make_scalar(m_road, "TrackWetness", 0.78, -800, 720)

# Dynamic SnowTracks relief node (identical to GE-66 proven shader)
snowtrack_code = r"""
float worldSize = max(TrackOrigin.z, 100.0);
float snowDepth = max(TrackOrigin.w, 1.0);
float dist = length(WorldPos.xy - TrackOrigin.xy);
float fade = saturate((worldSize * 0.475 - dist) / (worldSize * 0.10));
if (fade <= 0.001) return float4(0.0, 0.0, 1.0, 0.0);

float2 baseUV = frac(WorldPos.xy / worldSize);
float4 c0 = Texture2DSample(TrackTex, TrackTexSampler, baseUV);
float h0 = (c0.g * 0.38 - c0.r) * fade;
float2 pOff = (CamVecWS.xy / max(CamVecWS.z, 0.35)) * (h0 * snowDepth * 0.85 / worldSize);
float2 uv = frac(WorldPos.xy / worldSize - pOff);

float du = 1.5 / 1024.0;
float4 sC = Texture2DSample(TrackTex, TrackTexSampler, uv);
float4 sL = Texture2DSample(TrackTex, TrackTexSampler, frac(uv + float2(-du, 0.0)));
float4 sR = Texture2DSample(TrackTex, TrackTexSampler, frac(uv + float2( du, 0.0)));
float4 sD = Texture2DSample(TrackTex, TrackTexSampler, frac(uv + float2(0.0, -du)));
float4 sU = Texture2DSample(TrackTex, TrackTexSampler, frac(uv + float2(0.0,  du)));

float hL = (sL.g * 0.38 - sL.r) * fade;
float hR = (sR.g * 0.38 - sR.r) * fade;
float hD = (sD.g * 0.38 - sD.r) * fade;
float hU = (sU.g * 0.38 - sU.r) * fade;

float reliefScale = snowDepth * 1.15;
float dHdX = (hR - hL) * reliefScale;
float dHdY = (hU - hD) * reliefScale;
float3 nWS = normalize(float3(-dHdX, -dHdY, 1.0));
float depthOut = saturate(sC.r * fade);
return float4(nWS, depthOut);
"""

c_r_tr = make_custom(m_road, "SnowTrackRelief", unreal.CustomMaterialOutputType.CMOT_FLOAT4, snowtrack_code,
                     ["TrackTex", "WorldPos", "TrackOrigin", "CamVecWS"], -580, 920)
mel.connect_material_expressions(t_rd_tr, "", c_r_tr, "TrackTex")
mel.connect_material_expressions(wpos_r, "", c_r_tr, "WorldPos")
mel.connect_material_expressions(mpc_tr_r, "", c_r_tr, "TrackOrigin")
mel.connect_material_expressions(cam_r, "", c_r_tr, "CamVecWS")

road_col_code = r"""
float2 uv = WorldPos.xy * UVScale;
float3 asphCol = Texture2DSample(BaseTex, BaseTexSampler, uv).rgb * Tint.rgb;
float  asphRgh = Texture2DSample(RoughTex, RoughTexSampler, uv).r;

// Multi-scale world-space noise from SnowRTex (already seamless 1024x1024)
float nMacro = Texture2DSample(SnowRTex, SnowRTexSampler, WorldPos.xy * 0.00055).r;
float nMed   = Texture2DSample(SnowRTex, SnowRTexSampler, WorldPos.xy * 0.0022).r;
float nFine  = Texture2DSample(SnowRTex, SnowRTexSampler, WorldPos.xy * 0.0095).r;
float noise  = nMacro * 0.50 + nMed * 0.32 + nFine * 0.18;

// Exact distance to nearest curb in cm (0..600 cm)
float2 mapUV = saturate((WorldPos.xy + 68040.0) / 136080.0);
float distCm = Texture2DSample(RoadDistTex, RoadDistTexSampler, mapUV).r * 600.0;

// 1) Curb-side slush & packed snow (0..135 cm from curb, broken up organically)
float edgeBand = (1.0 - smoothstep(45.0, 145.0, distCm + (noise - 0.5) * 65.0)) * EdgeSnowAmt;

// 2) Tire-track worn dark damp asphalt lane (~115..290 cm from curb)
float trackBand = smoothstep(75.0, 145.0, distCm) * (1.0 - smoothstep(260.0, 355.0, distCm));
// Subtle twin tire ruts modulation
float rutNoise = 0.65 + 0.35 * sin(distCm * 0.075 + nMacro * 4.0);
float wetLane = saturate(trackBand * rutNoise * TrackWetness * (0.65 + 0.55 * nMed));

// 3) Center-line slush strip on wider roads (>290 cm from curb)
float centerBand = smoothstep(265.0, 345.0, distCm) * CenterSlushAmt * smoothstep(0.32, 0.72, noise);

// Dynamic vehicle snow tracks carve back toward wet dark asphalt
float dynTrack = saturate(TrackRelief.w);

// Combined snow/slush coverage
float snowCover = saturate(max(edgeBand, centerBand) * (1.0 - dynTrack * 0.85));
// Dirty slush transition zone right next to snow
float slushRim  = saturate(smoothstep(0.08, 0.45, snowCover) * (1.0 - smoothstep(0.45, 0.85, snowCover)) + edgeBand * 0.35 * (1.0 - nFine));

// Dark wet asphalt in tire tracks vs salt-dusted dry asphalt
float drySaltMask = saturate((1.0 - wetLane) * (1.0 - snowCover) * smoothstep(0.45, 0.78, nMacro));
float3 dampAsph = asphCol * lerp(0.82, 0.44, wetLane);
dampAsph = lerp(dampAsph, dampAsph * 1.18 + float3(0.09, 0.095, 0.10), drySaltMask * 0.42);

// Slush & snow colors
float3 slushCol = lerp(float3(0.24, 0.23, 0.22), float3(0.56, 0.57, 0.59), nFine);
float3 snowCol  = lerp(float3(0.76, 0.80, 0.86), float3(0.92, 0.94, 0.97), nMed);

float3 col = lerp(dampAsph, snowCol, smoothstep(0.18, 0.78, snowCover));
col = lerp(col, slushCol, slushRim * 0.65);
// Dynamic car tracks darken compressed snow slightly
col = lerp(col, dampAsph * 0.85, dynTrack * 0.55);

// Roughness: wet tire tracks glossy (0.28..0.42), salty dry patches matte (0.65..0.80), snow ~0.76
float asphRoughOut = lerp(lerp(0.66, 0.80, asphRgh), lerp(0.27, 0.42, asphRgh), wetLane);
float rgh = lerp(asphRoughOut, lerp(0.68, 0.84, nFine), smoothstep(0.25, 0.75, snowCover));
rgh = lerp(rgh, 0.34, slushRim * 0.55);
rgh = lerp(rgh, 0.32, dynTrack * 0.50);

return float4(col, saturate(rgh));
"""

road_nrm_code = r"""
float2 uv = WorldPos.xy * UVScale;
float3 nAsph = Texture2DSample(NormalTex, NormalTexSampler, uv).xyz * 2.0 - 1.0;
float3 nSnow = Texture2DSample(SnowNTex, SnowNTexSampler, WorldPos.xy * 0.005).xyz * 2.0 - 1.0;
float2 mapUV = saturate((WorldPos.xy + 68040.0) / 136080.0);
float distCm = Texture2DSample(RoadDistTex, RoadDistTexSampler, mapUV).r * 600.0;
float snowMask = saturate((1.0 - smoothstep(50.0, 150.0, distCm)) * EdgeSnowAmt);

float3 baseN = normalize(NrmWS + float3(nAsph.x, nAsph.y, 0.0) * 0.45);
float3 snowN = normalize(NrmWS + float3(nSnow.x, nSnow.y, 0.0) * 0.55);
float3 outN  = normalize(lerp(baseN, snowN, snowMask));
// Blend dynamic snow track relief normal
float dynW = saturate(TrackRelief.w * 0.85);
outN = normalize(lerp(outN, normalize(TrackRelief.xyz), dynW));
return outN;
"""

c_r_col = make_custom(
    m_road, "Mafia2RoadColorRough", unreal.CustomMaterialOutputType.CMOT_FLOAT4, road_col_code,
    ["WorldPos", "BaseTex", "RoughTex", "SnowRTex", "RoadDistTex", "TrackRelief", "UVScale", "Tint", "EdgeSnowAmount", "CenterSlushAmount", "TrackWetness"],
    -200, 100
)
for inp, node in [
    ("WorldPos", wpos_r), ("BaseTex", t_rd_d), ("RoughTex", t_rd_r), ("SnowRTex", t_rd_sr),
    ("RoadDistTex", t_rd_ed), ("TrackRelief", c_r_tr), ("UVScale", p_r_uv), ("Tint", p_r_tint),
    ("EdgeSnowAmount", p_r_snow), ("CenterSlushAmount", p_r_ctr), ("TrackWetness", p_r_wet),
]:
    mel.connect_material_expressions(node, "", c_r_col, inp)

c_r_nrm = make_custom(
    m_road, "Mafia2RoadNormalWS", unreal.CustomMaterialOutputType.CMOT_FLOAT3, road_nrm_code,
    ["WorldPos", "NrmWS", "NormalTex", "SnowNTex", "RoadDistTex", "TrackRelief", "UVScale", "EdgeSnowAmount"],
    -200, 480
)
for inp, node in [
    ("WorldPos", wpos_r), ("NrmWS", nrm_r), ("NormalTex", t_rd_n), ("SnowNTex", t_rd_sn),
    ("RoadDistTex", t_rd_ed), ("TrackRelief", c_r_tr), ("UVScale", p_r_uv), ("EdgeSnowAmount", p_r_snow),
]:
    mel.connect_material_expressions(node, "", c_r_nrm, inp)

r_rgb = make_mask(m_road, True, True, True, False, 100, 60)
r_rgh = make_mask(m_road, False, False, False, True, 100, 180)
mel.connect_material_expressions(c_r_col, "", r_rgb, "")
mel.connect_material_expressions(c_r_col, "", r_rgh, "")

mel.connect_material_property(r_rgb, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(r_rgh, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(c_r_nrm, "", unreal.MaterialProperty.MP_NORMAL)
mel.recompile_material(m_road)
eal.save_loaded_asset(m_road, False)

# Road instances
t_cob_d = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_stone_plinth_diff")
t_cob_n = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_stone_plinth_nor_dx")
t_cob_r = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_stone_plinth_rough")

mi_rd_haupt = create_or_load_mi(DEST_MAT, "MI_Fahrbahn_Haupt_Mafia2", m_road)
mel.set_material_instance_scalar_parameter_value(mi_rd_haupt, "UVScale", 0.0026)
mel.set_material_instance_vector_parameter_value(mi_rd_haupt, "Tint", unreal.LinearColor(0.54, 0.56, 0.60, 1.0))
mel.set_material_instance_scalar_parameter_value(mi_rd_haupt, "EdgeSnowAmount", 0.88)
mel.set_material_instance_scalar_parameter_value(mi_rd_haupt, "CenterSlushAmount", 0.48)
mel.set_material_instance_scalar_parameter_value(mi_rd_haupt, "TrackWetness", 0.84)
mel.update_material_instance(mi_rd_haupt)
eal.save_loaded_asset(mi_rd_haupt, False)

mi_rd_neben = create_or_load_mi(DEST_MAT, "MI_Fahrbahn_Neben_Mafia2", m_road)
mel.set_material_instance_scalar_parameter_value(mi_rd_neben, "UVScale", 0.0030)
mel.set_material_instance_vector_parameter_value(mi_rd_neben, "Tint", unreal.LinearColor(0.70, 0.72, 0.75, 1.0))
mel.set_material_instance_scalar_parameter_value(mi_rd_neben, "EdgeSnowAmount", 0.96)
mel.set_material_instance_scalar_parameter_value(mi_rd_neben, "CenterSlushAmount", 0.68)
mel.set_material_instance_scalar_parameter_value(mi_rd_neben, "TrackWetness", 0.68)
mel.update_material_instance(mi_rd_neben)
eal.save_loaded_asset(mi_rd_neben, False)

mi_rd_kopf = create_or_load_mi(DEST_MAT, "MI_Fahrbahn_Kopfstein_Mafia2", m_road)
mel.set_material_instance_scalar_parameter_value(mi_rd_kopf, "UVScale", 0.0052)
mel.set_material_instance_vector_parameter_value(mi_rd_kopf, "Tint", unreal.LinearColor(0.64, 0.61, 0.58, 1.0))
mel.set_material_instance_scalar_parameter_value(mi_rd_kopf, "EdgeSnowAmount", 0.92)
mel.set_material_instance_scalar_parameter_value(mi_rd_kopf, "CenterSlushAmount", 0.58)
mel.set_material_instance_scalar_parameter_value(mi_rd_kopf, "TrackWetness", 0.76)
if t_cob_d: mel.set_material_instance_texture_parameter_value(mi_rd_kopf, "BaseColorTex", t_cob_d)
if t_cob_n: mel.set_material_instance_texture_parameter_value(mi_rd_kopf, "NormalTex", t_cob_n)
if t_cob_r: mel.set_material_instance_texture_parameter_value(mi_rd_kopf, "RoughnessTex", t_cob_r)
mel.update_material_instance(mi_rd_kopf)
eal.save_loaded_asset(mi_rd_kopf, False)
print(f"[3A] Built M_Fahrbahn_Winter_Mafia2 + 3 MIs in {time.time()-t0:.1f}s")

# ==============================================================================
# PILLAR 3B: M_Gebaeude_Winter_WetBase (Damp Dark Grounded Plinths + Subtle Snow Rim)
# ==============================================================================
m_bld = create_or_reset_material(DEST_MAT, "M_Gebaeude_Winter_WetBase")
m_bld.set_editor_property("tangent_space_normal", True)

wpos_b  = mel.create_material_expression(m_bld, unreal.MaterialExpressionWorldPosition, -1100, -250)
uv_b    = mel.create_material_expression(m_bld, unreal.MaterialExpressionTextureCoordinate, -1100, -120)
t_b_d   = make_tex_obj_param(m_bld, "BaseColorTex", t_plaster_d, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, -1100, 20)
t_b_n   = make_tex_obj_param(m_bld, "NormalTex", t_plaster_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -1100, 160)
t_b_r   = make_tex_obj_param(m_bld, "RoughnessTex", t_plaster_r, unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE, -1100, 300)
t_b_ao  = make_tex_obj_param(m_bld, "AOTex", t_plaster_ao, unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE, -1100, 440)
t_b_hm  = make_tex_obj(m_bld, t_height, unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE, -1100, 580)
t_b_sr  = make_tex_obj(m_bld, t_snow_r, unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE, -1100, 720)

p_b_uv  = make_scalar(m_bld, "UVScale", 0.35, -800, -60)
p_b_rm  = make_scalar(m_bld, "RoughnessMul", 0.92, -800, 20)
p_b_ut  = make_scalar(m_bld, "UseTex", 1.0, -800, 100)
p_b_wh  = make_scalar(m_bld, "WetPlinthHeightCm", 68.0, -800, 180)
p_b_wd  = make_scalar(m_bld, "WetDarkenFactor", 0.52, -800, 260)
p_b_sr  = make_scalar(m_bld, "SnowRimStrength", 0.62, -800, 340)
p_b_tnt = make_vector(m_bld, "Tint", (0.85, 0.80, 0.72, 1.0), -800, 440)

bld_col_code = r"""
float2 uv = UV * UVScale;
float3 texCol = Texture2DSample(BaseTex, BaseTexSampler, uv).rgb;
float3 baseCol = lerp(float3(1.0, 1.0, 1.0), texCol, saturate(UseTex)) * Tint.rgb;
float  texRgh  = Texture2DSample(RoughTex, RoughTexSampler, uv).r;
float  baseRgh = saturate(lerp(0.85, texRgh, saturate(UseTex)) * RoughnessMul);
float  ao      = lerp(1.0, Texture2DSample(AOTex, AOTexSampler, uv).r, saturate(UseTex));

// Exact terrain ground height from T_TerrainHeight_1009 (encoded linearly over [-400..+4600] cm)
float2 mapUV = saturate((WorldPos.xy + 68040.0) / 136080.0);
float  groundZ = -400.0 + Texture2DSample(HeightTex, HeightTexSampler, mapUV).r * 5000.0;
float  hAbove  = WorldPos.z - groundZ;

// Organic capillary splash-water noise along wall base
float nWall1 = Texture2DSample(SnowRTex, SnowRTexSampler, float2((WorldPos.x + WorldPos.y) * 0.0045, WorldPos.z * 0.006)).r;
float nWall2 = Texture2DSample(SnowRTex, SnowRTexSampler, float2((WorldPos.x - WorldPos.y) * 0.014, WorldPos.z * 0.018)).r;
float splashNoise = (nWall1 * 0.65 + nWall2 * 0.35 - 0.5) * 28.0;

// Damp dark splash zone (0 .. WetPlinthHeightCm above terrain)
float wetMask = 1.0 - smoothstep(4.0, max(WetPlinthHeightCm, 25.0), hAbove + splashNoise);
// Extra grime right near ground (0..26 cm)
float grimeMask = 1.0 - smoothstep(-5.0, 26.0, hAbove + splashNoise * 0.5);

float3 col = baseCol * lerp(1.0, WetDarkenFactor, wetMask);
col *= lerp(1.0, 0.78, grimeMask * 0.65);

// Subtle winter snow/salt rim hugging the very foot of the wall (0..20 cm)
float snowRim = (1.0 - smoothstep(-8.0, 20.0, hAbove + splashNoise * 0.65)) * SnowRimStrength * smoothstep(0.32, 0.78, nWall1);
float3 snowCol = float3(0.84, 0.87, 0.92);
col = lerp(col, snowCol, snowRim * 0.68);

// Wetness lowers roughness in splash zone
float rgh = lerp(baseRgh, min(baseRgh, 0.42), wetMask * 0.78);
rgh = lerp(rgh, 0.76, snowRim * 0.65);

return float4(col * lerp(0.85, 1.0, ao), saturate(rgh));
"""

bld_nrm_code = r"""
float2 uv = UV * UVScale;
float3 n = Texture2DSample(NormalTex, NormalTexSampler, uv).xyz * 2.0 - 1.0;
return normalize(lerp(float3(0.0, 0.0, 1.0), n, saturate(UseTex)));
"""

c_b_col = make_custom(
    m_bld, "WetBaseColorRough", unreal.CustomMaterialOutputType.CMOT_FLOAT4, bld_col_code,
    ["WorldPos", "UV", "BaseTex", "RoughTex", "AOTex", "HeightTex", "SnowRTex", "UVScale", "RoughnessMul", "UseTex", "WetPlinthHeightCm", "WetDarkenFactor", "SnowRimStrength", "Tint"],
    -200, 60
)
for inp, node in [
    ("WorldPos", wpos_b), ("UV", uv_b), ("BaseTex", t_b_d), ("RoughTex", t_b_r),
    ("AOTex", t_b_ao), ("HeightTex", t_b_hm), ("SnowRTex", t_b_sr),
    ("UVScale", p_b_uv), ("RoughnessMul", p_b_rm), ("UseTex", p_b_ut),
    ("WetPlinthHeightCm", p_b_wh), ("WetDarkenFactor", p_b_wd), ("SnowRimStrength", p_b_sr), ("Tint", p_b_tnt),
]:
    mel.connect_material_expressions(node, "", c_b_col, inp)

c_b_nrm = make_custom(
    m_bld, "WetBaseNormalTS", unreal.CustomMaterialOutputType.CMOT_FLOAT3, bld_nrm_code,
    ["UV", "NormalTex", "UVScale", "UseTex"], -200, 460
)
for inp, node in [("UV", uv_b), ("NormalTex", t_b_n), ("UVScale", p_b_uv), ("UseTex", p_b_ut)]:
    mel.connect_material_expressions(node, "", c_b_nrm, inp)

b_rgb = make_mask(m_bld, True, True, True, False, 100, 20)
b_rgh = make_mask(m_bld, False, False, False, True, 100, 140)
mel.connect_material_expressions(c_b_col, "", b_rgb, "")
mel.connect_material_expressions(c_b_col, "", b_rgh, "")

mel.connect_material_property(b_rgb, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(b_rgh, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(c_b_nrm, "", unreal.MaterialProperty.MP_NORMAL)
mel.recompile_material(m_bld)
eal.save_loaded_asset(m_bld, False)
print(f"[3B] Built M_Gebaeude_Winter_WetBase in {time.time()-t0:.1f}s")

# ==============================================================================
# ASSIGN MATERIALS TO LEVEL ACTORS (NEVER OVERWRITING ORIGINAL ASSETS!)
# ==============================================================================
def clone_facade_to_wetbase(orig_mi, new_name, is_sockel=False):
    mi = create_or_load_mi(DEST_MAT, new_name, m_bld)
    if isinstance(orig_mi, unreal.MaterialInstance):
        for p in orig_mi.get_editor_property("scalar_parameter_values"):
            pname = str(p.parameter_info.name)
            val = float(p.parameter_value)
            if pname in ("UVScale", "RoughnessMul", "UseTex"):
                mel.set_material_instance_scalar_parameter_value(mi, pname, val)
            elif pname == "Roughness":
                mel.set_material_instance_scalar_parameter_value(mi, "RoughnessMul", val)
        for p in orig_mi.get_editor_property("vector_parameter_values"):
            pname = str(p.parameter_info.name)
            if pname == "Tint":
                mel.set_material_instance_vector_parameter_value(mi, "Tint", p.parameter_value)
        for p in orig_mi.get_editor_property("texture_parameter_values"):
            pname = str(p.parameter_info.name)
            if pname in ("BaseColorTex", "NormalTex", "RoughnessTex", "AOTex") and p.parameter_value:
                mel.set_material_instance_texture_parameter_value(mi, pname, p.parameter_value)
    # Plinths get slightly taller & darker damp splash band (72 cm), upper facades 62 cm
    mel.set_material_instance_scalar_parameter_value(mi, "WetPlinthHeightCm", 74.0 if is_sockel else 62.0)
    mel.set_material_instance_scalar_parameter_value(mi, "WetDarkenFactor", 0.48 if is_sockel else 0.56)
    mel.set_material_instance_scalar_parameter_value(mi, "SnowRimStrength", 0.68 if is_sockel else 0.52)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi, False)
    return mi

actors = eas.get_all_level_actors()
stats = {"window_slots": 0, "road_slots": 0, "facade_slots": 0}

for a in actors:
    if not isinstance(a, unreal.StaticMeshActor):
        continue
    lbl = a.get_actor_label()
    smc = a.static_mesh_component
    sm = smc.static_mesh if smc else None
    if not sm:
        continue

    # 1) Windows
    if lbl == "SM_Gebaeude_v6_Glas":
        smc.set_material(0, mi_win_apt)
        stats["window_slots"] += 1
    elif lbl == "SM_Landmark_Schlossschule":
        for i in range(smc.get_num_materials()):
            sn = str(sm.static_materials[i].material_slot_name)
            if sn == "MAT_Schule_Glas":
                smc.set_material(i, mi_win_schule)
                stats["window_slots"] += 1
            elif sn in ("MAT_Schule_Rustika", "MAT_Schule_Putz", "MAT_Schule_Sandstein"):
                orig = smc.get_material(i)
                # Always load original from Landmarks_Schlossberg so reruns stay idempotent!
                orig_path = f"/Game/SektorC/Map/Landmarks_Schlossberg/Materials/MI_{sn.replace('MAT_', '')}"
                orig_asset = unreal.load_asset(orig_path) or orig
                mi_new = clone_facade_to_wetbase(orig_asset, f"MI_{sn.replace('MAT_', '')}_WetBase", is_sockel=("Rustika" in sn))
                smc.set_material(i, mi_new)
                stats["facade_slots"] += 1
    elif lbl == "SM_Landmark_Netto":
        for i in range(smc.get_num_materials()):
            sn = str(sm.static_materials[i].material_slot_name)
            if sn == "MAT_Netto_Glas":
                smc.set_material(i, mi_win_netto)
                stats["window_slots"] += 1
            elif sn in ("MAT_Netto_Sockel", "MAT_Netto_Putz"):
                orig_path = f"/Game/SektorC/Map/Landmarks_Schlossberg/Materials/MI_{sn.replace('MAT_', '')}"
                orig_asset = unreal.load_asset(orig_path) or smc.get_material(i)
                mi_new = clone_facade_to_wetbase(orig_asset, f"MI_{sn.replace('MAT_', '')}_WetBase", is_sockel=("Sockel" in sn))
                smc.set_material(i, mi_new)
                stats["facade_slots"] += 1

    # 2) Road
    elif lbl == "SM_Strassen_Fahrbahn_v6":
        for i in range(smc.get_num_materials()):
            sn = str(sm.static_materials[i].material_slot_name)
            if sn == "MAT_Asphalt_Hauptstrasse":
                smc.set_material(i, mi_rd_haupt)
                stats["road_slots"] += 1
            elif sn == "MAT_Asphalt_Nebenstrasse":
                smc.set_material(i, mi_rd_neben)
                stats["road_slots"] += 1
            elif sn == "MAT_Kopfsteinpflaster":
                smc.set_material(i, mi_rd_kopf)
                stats["road_slots"] += 1

    # 3) Building facades & plinths
    elif lbl == "SM_Gebaeude_v6_Fassaden_Sockel":
        target_slots = {
            "MAT_Sockel_Porphyr", "MAT_Sockel_Sandstein", "MAT_Sandstein_Kirche",
            "MAT_Putz_Ocker", "MAT_Putz_Creme", "MAT_Putz_Terrakotta",
            "MAT_Putz_Altrosa", "MAT_Putz_Salbei", "MAT_Putz_Steingrau",
            "MAT_Putz_Weiss", "MAT_Klinker_Rot",
        }
        for i in range(smc.get_num_materials()):
            sn = str(sm.static_materials[i].material_slot_name)
            if sn in target_slots:
                orig_path = f"/Game/SektorC/Map/Gebaeude_v6/Materials/MI_Geb6_{sn.replace('MAT_', '')}"
                orig_asset = unreal.load_asset(orig_path) or smc.get_material(i)
                mi_new = clone_facade_to_wetbase(orig_asset, f"MI_Geb6_{sn.replace('MAT_', '')}_WetBase", is_sockel=("Sockel" in sn))
                smc.set_material(i, mi_new)
                stats["facade_slots"] += 1

print(f"[4] Assigned materials: {stats} in {time.time()-t0:.1f}s")

# ==============================================================================
# PLACE 3D SNOWBANKS AS HISM ALONG CURBS (WITH EXACT TERRAIN/ROAD LINE TRACE!)
# ==============================================================================
for a in list(eas.get_all_level_actors()):
    if a.get_actor_label() == "SektorC_Schneewaelle_Bordstein":
        eas.destroy_actor(a)

sb_actor = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
sb_actor.set_actor_label("SektorC_Schneewaelle_Bordstein")
sb_actor.set_folder_path("Winter_v2")

# Create root scene component + 2 HISM components
root_comp = unreal.SceneComponent(outer=sb_actor, name="Root")
sb_actor.set_editor_property("root_component", root_comp)
root_comp.register_component()

def add_hism(actor, comp_name, mesh):
    hism = unreal.HierarchicalInstancedStaticMeshComponent(outer=actor, name=comp_name)
    hism.attach_to_component(actor.root_component, unreal.Name(), unreal.AttachmentRule.KEEP_RELATIVE, unreal.AttachmentRule.KEEP_RELATIVE, unreal.AttachmentRule.KEEP_RELATIVE, False)
    hism.set_static_mesh(mesh)
    hism.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    hism.set_cast_shadow(True)
    hism.set_cull_distances(0, 18000)
    hism.register_component()
    actor.add_instance_component(hism)
    return hism

hism_a = add_hism(sb_actor, "HISM_Schneewall_Bordstein_A", sm_snow_a)
hism_b = add_hism(sb_actor, "HISM_Schneewall_Bordstein_B", sm_snow_b)

with open(CURB_JSON, "r", encoding="utf-8") as fp:
    candidates = json.load(fp)

def trace_z(x, y, z_hint):
    start = unreal.Vector(x, y, z_hint + 180.0)
    end   = unreal.Vector(x, y, z_hint - 260.0)
    hit = unreal.SystemLibrary.line_trace_single(
        world, start, end,
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True, [], unreal.DrawDebugTrace.NONE, True
    )
    if hit and hit.to_tuple()[0]:
        loc = hit.to_tuple()[4]
        return float(loc.z)
    return None

placed_a = 0
placed_b = 0
skipped_trace = 0
skipped_slope = 0

for c in candidates:
    x, y, z_hint = c["x"], c["y"], c["z"]
    tx, ty = c["tx"], c["ty"]
    half_len = 165.0 if c["variant"] == "A" else 130.0

    zc = trace_z(x, y, z_hint)
    z1 = trace_z(x - tx * half_len, y - ty * half_len, z_hint)
    z2 = trace_z(x + tx * half_len, y + ty * half_len, z_hint)
    if zc is None or z1 is None or z2 is None:
        skipped_trace += 1
        continue
    dz = z2 - z1
    # Reject steep steps/cliffs (> 55 cm over 3.3m) or huge mid-dip (floating check)
    z_mid_line = 0.5 * (z1 + z2)
    if abs(dz) > 55.0 or abs(zc - z_mid_line) > 18.0:
        skipped_slope += 1
        continue

    pitch_deg = math.degrees(math.atan2(dz, 2.0 * half_len))
    # Place 2 cm recessed into gutter so -25cm skirt is 100% embedded
    z_place = min(zc, z_mid_line) - 2.0
    xf = unreal.Transform(
        location=unreal.Vector(x, y, z_place),
        rotation=unreal.Rotator(pitch=pitch_deg, yaw=c["yaw"], roll=0.0),
        scale=unreal.Vector(c["sx"], c["sy"], c["sz"])
    )
    if c["variant"] == "A":
        hism_a.add_instance(xf, True)
        placed_a += 1
    else:
        hism_b.add_instance(xf, True)
        placed_b += 1

print(f"[5] Placed 3D snowbanks: A={placed_a}, B={placed_b}, TOTAL={placed_a+placed_b} (skipped_trace={skipped_trace}, skipped_slope={skipped_slope}) in {time.time()-t0:.1f}s")

# ==============================================================================
# SAVE ALL DIRTY PACKAGES & LEVEL
# ==============================================================================
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_c = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_m = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"[6] SAVED ALL. DIRTY_CHECK: content={len(dirty_c)}, maps={len(dirty_m)} (total elapsed {time.time()-t0:.1f}s)")


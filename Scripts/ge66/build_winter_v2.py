
import unreal, os, time

t0 = time.time()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

SRC_TEX_DIR = r"D:\SektorC\Assets\Winter_v2\Textures"
DEST_TEX_PATH = "/Game/SektorC/Textures/Winter_v2"
DEST_MAT_PATH = "/Game/SektorC/Materials/Winter_v2"

# ------------------------------------------------------------------
# 1. Import 9 seamless 1024x1024 PBR textures into /Game/SektorC/Textures/Winter_v2
# ------------------------------------------------------------------
tex_specs = [
    ("T_Bordstein_Granit_D",    "diff"),
    ("T_Bordstein_Granit_N",    "norm"),
    ("T_Bordstein_Granit_R",    "gray"),
    ("T_Bordstein_Granit_AO",   "gray"),
    ("T_Schnee_Dick_N",         "norm"),
    ("T_Schnee_Dick_R",         "gray"),
    ("T_Buergersteig_Platten_D","diff"),
    ("T_Buergersteig_Platten_N","norm"),
    ("T_Buergersteig_Platten_R","gray"),
]

tasks = []
for name, kind in tex_specs:
    fpath = os.path.join(SRC_TEX_DIR, name + ".png")
    task = unreal.AssetImportTask()
    task.filename = fpath
    task.destination_path = DEST_TEX_PATH
    task.destination_name = name
    task.replace_existing = True
    task.automated = True
    task.save = False
    tasks.append(task)

at.import_asset_tasks(tasks)

textures = {}
for name, kind in tex_specs:
    ap = f"{DEST_TEX_PATH}/{name}"
    tex = unreal.load_asset(ap)
    assert tex is not None, f"Failed to import {ap}"
    if kind == "norm":
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property("srgb", False)
    elif kind == "gray":
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_GRAYSCALE)
        tex.set_editor_property("srgb", False)
    else:
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT)
        tex.set_editor_property("srgb", True)
    tex.set_editor_property("address_x", unreal.TextureAddress.TA_WRAP)
    tex.set_editor_property("address_y", unreal.TextureAddress.TA_WRAP)
    tex.modify()
    eal.save_loaded_asset(tex, False)
    textures[name] = tex
print(f"Imported & configured {len(textures)} textures in {time.time()-t0:.1f}s")

rt_tracks = unreal.load_asset("/Game/SektorC/Materials/RT_SnowTracks")
mpc_tracks = unreal.load_asset("/Game/SektorC/Materials/MPC_SnowTracks")
assert rt_tracks and mpc_tracks, "Missing RT_SnowTracks or MPC_SnowTracks"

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

def add_snow_track_custom(mat, x, y):
    code = """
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
    tex_obj = make_tex_obj(mat, rt_tracks, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR, x - 300, y - 120)
    wpos = mel.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, x - 300, y)
    mpc_node = mel.create_material_expression(mat, unreal.MaterialExpressionCollectionParameter, x - 300, y + 120)
    mpc_node.set_editor_property("collection", mpc_tracks)
    mpc_node.set_editor_property("parameter_name", "TrackOrigin")
    cam_vec = mel.create_material_expression(mat, unreal.MaterialExpressionCameraVectorWS, x - 300, y + 240)
    c = make_custom(mat, "SnowTrackRelief", unreal.CustomMaterialOutputType.CMOT_FLOAT4, code,
                    ["TrackTex", "WorldPos", "TrackOrigin", "CamVecWS"], x, y)
    mel.connect_material_expressions(tex_obj, "", c, "TrackTex")
    mel.connect_material_expressions(wpos, "", c, "WorldPos")
    mel.connect_material_expressions(mpc_node, "", c, "TrackOrigin")
    mel.connect_material_expressions(cam_vec, "", c, "CamVecWS")
    return c, wpos

# ==================================================================
# 2. M_Bordstein_Granit_Winter (World-Space Triplanar Granite + Snow Cap + Wet Slush Base + SnowTracks)
# ==================================================================
m_curb = create_or_reset_material(DEST_MAT_PATH, "M_Bordstein_Granit_Winter")
m_curb.set_editor_property("tangent_space_normal", False)

# Shared inputs
track_c, wpos_c = add_snow_track_custom(m_curb, -300, 600)
vnorm_c = mel.create_material_expression(m_curb, unreal.MaterialExpressionVertexNormalWS, -600, -100)
t_gran_d = make_tex_obj_param(m_curb, "GranitDiffTex", textures["T_Bordstein_Granit_D"], unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, -900, -400)
t_gran_n = make_tex_obj_param(m_curb, "GranitNormTex", textures["T_Bordstein_Granit_N"], unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -900, -240)
t_gran_r = make_tex_obj_param(m_curb, "GranitRoughTex", textures["T_Bordstein_Granit_R"], unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, -80)
t_gran_ao = make_tex_obj_param(m_curb, "GranitAOTex", textures["T_Bordstein_Granit_AO"], unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 80)
t_snow_n = make_tex_obj_param(m_curb, "SnowNormTex", textures["T_Schnee_Dick_N"], unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -900, 240)
t_snow_r = make_tex_obj_param(m_curb, "SnowRoughTex", textures["T_Schnee_Dick_R"], unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 400)

p_tile = make_scalar(m_curb, "WorldTileSizeCm", 180.0, -600, -350)
p_snow_amt = make_scalar(m_curb, "SnowAmount", 0.90, -600, -270)
p_snow_thr = make_scalar(m_curb, "SnowThreshold", 0.68, -600, -190)
p_slush = make_scalar(m_curb, "WetSlushStrength", 0.62, -600, -20)
p_track_str = make_scalar(m_curb, "SnowTrackStrength", 0.70, -600, 60)
p_snow_thick = make_scalar(m_curb, "SnowThicknessCm", 2.5, -600, 140)
p_snow_col = make_vector(m_curb, "SnowColor", (0.86, 0.90, 0.96, 1.0), -600, 220)
p_gran_tint = make_vector(m_curb, "GranitTint", (0.96, 0.96, 0.97, 1.0), -600, 340)

# Custom node 1: Compute BaseColor (RGB) + Roughness (A)
curb_col_hlsl = """
float3 n = normalize(VNorm);
float3 w = pow(abs(n), 4.0);
w /= max(w.x + w.y + w.z, 0.0001);

float invT = 1.0 / max(TileCm, 20.0);
float2 uvX = float2(WPos.y, WPos.z) * invT;
float2 uvY = float2(WPos.x, WPos.z) * invT;
float2 uvZ = float2(WPos.x, WPos.y) * invT;

float3 diff = Texture2DSample(GranitDiff, GranitDiffSampler, uvX).rgb * w.x
            + Texture2DSample(GranitDiff, GranitDiffSampler, uvY).rgb * w.y
            + Texture2DSample(GranitDiff, GranitDiffSampler, uvZ).rgb * w.z;
diff *= GranitTint.rgb;

float rough = Texture2DSample(GranitRough, GranitRoughSampler, uvX).r * w.x
            + Texture2DSample(GranitRough, GranitRoughSampler, uvY).r * w.y
            + Texture2DSample(GranitRough, GranitRoughSampler, uvZ).r * w.z;

float ao = Texture2DSample(GranitAO, GranitAOSampler, uvX).r * w.x
         + Texture2DSample(GranitAO, GranitAOSampler, uvY).r * w.y
         + Texture2DSample(GranitAO, GranitAOSampler, uvZ).r * w.z;

// Procedural multi-scale world noise for snow drifts & slush splash
float macroN = sin(WPos.x * 0.008 + sin(WPos.y * 0.011)) * 0.5 + 0.5;
float detailN = sin(WPos.x * 0.037 - WPos.y * 0.029) * 0.5 + 0.5;
float driftN = macroN * 0.65 + detailN * 0.35;

// Mafia-2 wet/dark slushy lower vertical face
float isSide = 1.0 - saturate(n.z * 2.2);
float slushVar = saturate(0.45 + 0.55 * detailN) * isSide * WetSlush;
float3 wetCol = diff * lerp(1.0, 0.46, slushVar);
// Subtle brownish-grey road-salt grime at very bottom splash
wetCol = lerp(wetCol, float3(0.14, 0.13, 0.12), slushVar * 0.28);
float wetRough = lerp(rough, 0.30, slushVar * 0.85);

// Snow cap on top face + slight spill over chamfer
float snowMask = saturate((n.z - SnowThr + (driftN - 0.5) * 0.16) * 7.0) * SnowAmt;
float trackDepth = saturate(TrackOut.a * TrackStr);
snowMask *= (1.0 - trackDepth * 0.55);

float2 snowUV = WPos.xy / 320.0;
float snowR = Texture2DSample(SnowRough, SnowRoughSampler, snowUV).r;
float3 snowC = SnowCol.rgb * lerp(0.95, 1.04, driftN);
// Slightly compressed/bluish shadow inside snow tracks
snowC = lerp(snowC, snowC * float3(0.76, 0.82, 0.90), trackDepth * 0.6);

float3 finalCol = lerp(wetCol, snowC, snowMask) * lerp(ao, 1.0, snowMask * 0.85);
float finalRough = lerp(wetRough, snowR, snowMask);
return float4(finalCol, finalRough);
"""

curb_col_node = make_custom(
    m_curb, "CurbColorRough", unreal.CustomMaterialOutputType.CMOT_FLOAT4, curb_col_hlsl,
    ["WPos", "VNorm", "GranitDiff", "GranitRough", "GranitAO", "SnowRough",
     "TileCm", "SnowAmt", "SnowThr", "WetSlush", "TrackOut", "TrackStr", "SnowCol", "GranitTint"],
    100, -100
)
for inp, src in [
    ("WPos", wpos_c), ("VNorm", vnorm_c), ("GranitDiff", t_gran_d), ("GranitRough", t_gran_r),
    ("GranitAO", t_gran_ao), ("SnowRough", t_snow_r), ("TileCm", p_tile), ("SnowAmt", p_snow_amt),
    ("SnowThr", p_snow_thr), ("WetSlush", p_slush), ("TrackOut", track_c), ("TrackStr", p_track_str),
    ("SnowCol", p_snow_col), ("GranitTint", p_gran_tint)
]:
    mel.connect_material_expressions(src, "", curb_col_node, inp)

# Custom node 2: World-Space Normal (Triplanar Granite Normal blended with Thick Snow Normal + Track Normal)
curb_norm_hlsl = """
float3 n = normalize(VNorm);
float3 w = pow(abs(n), 4.0);
w /= max(w.x + w.y + w.z, 0.0001);

float invT = 1.0 / max(TileCm, 20.0);
float2 uvX = float2(WPos.y, WPos.z) * invT;
float2 uvY = float2(WPos.x, WPos.z) * invT;
float2 uvZ = float2(WPos.x, WPos.y) * invT;

float3 tnX = Texture2DSample(GranitNorm, GranitNormSampler, uvX).xyz;
float3 tnY = Texture2DSample(GranitNorm, GranitNormSampler, uvY).xyz;
float3 tnZ = Texture2DSample(GranitNorm, GranitNormSampler, uvZ).xyz;

// Whiteout triplanar normal blend into World Space
float3 nX = float3(n.x, tnX.x * sign(n.x) + n.y, tnX.y + n.z);
float3 nY = float3(tnY.x + n.x, n.y, tnY.y + n.z);
float3 nZ = float3(tnZ.x + n.x, tnZ.y + n.y, n.z);
float3 granN = normalize(nX * w.x + nY * w.y + nZ * w.z);

float macroN = sin(WPos.x * 0.008 + sin(WPos.y * 0.011)) * 0.5 + 0.5;
float detailN = sin(WPos.x * 0.037 - WPos.y * 0.029) * 0.5 + 0.5;
float driftN = macroN * 0.65 + detailN * 0.35;
float snowMask = saturate((n.z - SnowThr + (driftN - 0.5) * 0.16) * 7.0) * SnowAmt;

float2 snowUV = WPos.xy / 320.0;
float3 sn = Texture2DSample(SnowNorm, SnowNormSampler, snowUV).xyz;
float3 snowNWS = normalize(float3(sn.x * 0.85 + n.x, sn.y * 0.85 + n.y, max(n.z, 0.2)));

float3 outN = normalize(lerp(granN, snowNWS, snowMask));
float trackD = saturate(TrackOut.a * TrackStr);
outN = normalize(lerp(outN, TrackOut.rgb, trackD * snowMask * 0.85));
return outN;
"""

curb_norm_node = make_custom(
    m_curb, "CurbNormalWS", unreal.CustomMaterialOutputType.CMOT_FLOAT3, curb_norm_hlsl,
    ["WPos", "VNorm", "GranitNorm", "SnowNorm", "TileCm", "SnowAmt", "SnowThr", "TrackOut", "TrackStr"],
    100, 260
)
for inp, src in [
    ("WPos", wpos_c), ("VNorm", vnorm_c), ("GranitNorm", t_gran_n), ("SnowNorm", t_snow_n),
    ("TileCm", p_tile), ("SnowAmt", p_snow_amt), ("SnowThr", p_snow_thr), ("TrackOut", track_c), ("TrackStr", p_track_str)
]:
    mel.connect_material_expressions(src, "", curb_norm_node, inp)

# Custom node 3: Subtle WPO snow cap lift on top of curb
curb_wpo_hlsl = """
float3 n = normalize(VNorm);
float macroN = sin(WPos.x * 0.008 + sin(WPos.y * 0.011)) * 0.5 + 0.5;
float topMask = saturate((n.z - 0.72) * 5.0) * SnowAmt;
float lift = SnowThick * topMask * (0.75 + 0.35 * macroN);
return float3(0.0, 0.0, lift);
"""
curb_wpo_node = make_custom(
    m_curb, "CurbSnowWPO", unreal.CustomMaterialOutputType.CMOT_FLOAT3, curb_wpo_hlsl,
    ["WPos", "VNorm", "SnowAmt", "SnowThick"], 100, 520
)
for inp, src in [("WPos", wpos_c), ("VNorm", vnorm_c), ("SnowAmt", p_snow_amt), ("SnowThick", p_snow_thick)]:
    mel.connect_material_expressions(src, "", curb_wpo_node, inp)

# Split CurbColorRough -> RGB BaseColor, A Roughness
c_rgb = mel.create_material_expression(m_curb, unreal.MaterialExpressionComponentMask, 340, -140)
c_rgb.set_editor_property("r", True); c_rgb.set_editor_property("g", True); c_rgb.set_editor_property("b", True); c_rgb.set_editor_property("a", False)
mel.connect_material_expressions(curb_col_node, "", c_rgb, "")
c_a = mel.create_material_expression(m_curb, unreal.MaterialExpressionComponentMask, 340, -20)
c_a.set_editor_property("r", False); c_a.set_editor_property("g", False); c_a.set_editor_property("b", False); c_a.set_editor_property("a", True)
mel.connect_material_expressions(curb_col_node, "", c_a, "")

mel.connect_material_property(c_rgb, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(c_a, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(curb_norm_node, "", unreal.MaterialProperty.MP_NORMAL)
mel.connect_material_property(curb_wpo_node, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)

mel.recompile_material(m_curb)
eal.save_loaded_asset(m_curb, False)

mi_curb = create_or_load_mi(DEST_MAT_PATH, "MI_Bordstein_Granit_Winter", m_curb)
mel.set_material_instance_scalar_parameter_value(mi_curb, "WorldTileSizeCm", 180.0)
mel.set_material_instance_scalar_parameter_value(mi_curb, "SnowAmount", 0.92)
mel.set_material_instance_scalar_parameter_value(mi_curb, "SnowThreshold", 0.66)
mel.set_material_instance_scalar_parameter_value(mi_curb, "WetSlushStrength", 0.65)
mel.set_material_instance_scalar_parameter_value(mi_curb, "SnowThicknessCm", 2.5)
eal.save_loaded_asset(mi_curb, False)
print("Created M_Bordstein_Granit_Winter & MI_Bordstein_Granit_Winter")

# ==================================================================
# 3. M_Buergersteig_Winter (World-Space Sidewalk Slabs + Patchy Thicker Winter Snow + SnowTracks)
# ==================================================================
m_sw = create_or_reset_material(DEST_MAT_PATH, "M_Buergersteig_Winter")
m_sw.set_editor_property("tangent_space_normal", False)

sw_track, sw_wpos = add_snow_track_custom(m_sw, -300, 560)
sw_vnorm = mel.create_material_expression(m_sw, unreal.MaterialExpressionVertexNormalWS, -600, -100)
sw_d = make_tex_obj_param(m_sw, "SlabDiffTex", textures["T_Buergersteig_Platten_D"], unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, -900, -320)
sw_n = make_tex_obj_param(m_sw, "SlabNormTex", textures["T_Buergersteig_Platten_N"], unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -900, -160)
sw_r = make_tex_obj_param(m_sw, "SlabRoughTex", textures["T_Buergersteig_Platten_R"], unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 0)
sw_sn = make_tex_obj_param(m_sw, "SnowNormTex", textures["T_Schnee_Dick_N"], unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -900, 160)
sw_sr = make_tex_obj_param(m_sw, "SnowRoughTex", textures["T_Schnee_Dick_R"], unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 320)

sw_tile = make_scalar(m_sw, "SlabTileCm", 200.0, -600, -320)
sw_snow_amt = make_scalar(m_sw, "SnowAmount", 0.88, -600, -240)
sw_track_str = make_scalar(m_sw, "SnowTrackStrength", 1.0, -600, -160)
sw_thick = make_scalar(m_sw, "SnowThicknessCm", 3.0, -600, -20)
sw_snow_col = make_vector(m_sw, "SnowColor", (0.85, 0.89, 0.95, 1.0), -600, 80)

sw_col_hlsl = """
float2 uv = WPos.xy / max(TileCm, 20.0);
float3 slabCol = Texture2DSample(SlabDiff, SlabDiffSampler, uv).rgb * 0.82;
float slabR = Texture2DSample(SlabRough, SlabRoughSampler, uv).r;

// Organic foot-traffic / wind-drift snow mask (patches of damp trampled stone + thicker snow edges)
float n1 = sin(WPos.x * 0.0045 + cos(WPos.y * 0.0052)) * 0.5 + 0.5;
float n2 = sin(WPos.x * 0.017 - WPos.y * 0.019 + n1 * 2.5) * 0.5 + 0.5;
float n3 = sin(WPos.x * 0.051 + WPos.y * 0.043) * 0.5 + 0.5;
float patchN = n1 * 0.50 + n2 * 0.35 + n3 * 0.15;

float snowMask = saturate((patchN - (1.0 - SnowAmt) * 0.72) * 3.4) * saturate(VNorm.z * 2.0);
float trackD = saturate(TrackOut.a * TrackStr);
// Footsteps/tires push snow aside slightly to reveal damp darker snow/stone
float effectiveSnow = saturate(snowMask * (1.0 - trackD * 0.42));

// Damp darker slabs around snow edges (Mafia-2 wet melt fringe)
float dampEdge = saturate((0.65 - effectiveSnow) * 2.0);
slabCol *= lerp(1.0, 0.72, dampEdge);
slabR = lerp(slabR, 0.36, dampEdge * 0.7);

float2 snowUV = WPos.xy / 380.0;
float snowR = Texture2DSample(SnowRough, SnowRoughSampler, snowUV).r;
float3 snowC = SnowCol.rgb * lerp(0.94, 1.04, n2);
snowC = lerp(snowC, snowC * float3(0.75, 0.81, 0.90), trackD * 0.65);

float3 outCol = lerp(slabCol, snowC, effectiveSnow);
float outRough = lerp(slabR, snowR, effectiveSnow);
return float4(outCol, outRough);
"""

sw_col_node = make_custom(
    m_sw, "SidewalkColorRough", unreal.CustomMaterialOutputType.CMOT_FLOAT4, sw_col_hlsl,
    ["WPos", "VNorm", "SlabDiff", "SlabRough", "SnowRough", "TileCm", "SnowAmt", "TrackOut", "TrackStr", "SnowCol"],
    100, -100
)
for inp, src in [
    ("WPos", sw_wpos), ("VNorm", sw_vnorm), ("SlabDiff", sw_d), ("SlabRough", sw_r), ("SnowRough", sw_sr),
    ("TileCm", sw_tile), ("SnowAmt", sw_snow_amt), ("TrackOut", sw_track), ("TrackStr", sw_track_str), ("SnowCol", sw_snow_col)
]:
    mel.connect_material_expressions(src, "", sw_col_node, inp)

sw_norm_hlsl = """
float3 n = normalize(VNorm);
float2 uv = WPos.xy / max(TileCm, 20.0);
float3 sbn = Texture2DSample(SlabNorm, SlabNormSampler, uv).xyz;
float3 slabNWS = normalize(float3(sbn.x + n.x, sbn.y + n.y, max(n.z, 0.2)));

float n1 = sin(WPos.x * 0.0045 + cos(WPos.y * 0.0052)) * 0.5 + 0.5;
float n2 = sin(WPos.x * 0.017 - WPos.y * 0.019 + n1 * 2.5) * 0.5 + 0.5;
float n3 = sin(WPos.x * 0.051 + WPos.y * 0.043) * 0.5 + 0.5;
float patchN = n1 * 0.50 + n2 * 0.35 + n3 * 0.15;
float snowMask = saturate((patchN - (1.0 - SnowAmt) * 0.72) * 3.4) * saturate(n.z * 2.0);

float2 snowUV = WPos.xy / 380.0;
float3 sn = Texture2DSample(SnowNorm, SnowNormSampler, snowUV).xyz;
float3 snowNWS = normalize(float3(sn.x * 0.9 + n.x, sn.y * 0.9 + n.y, max(n.z, 0.2)));

float3 outN = normalize(lerp(slabNWS, snowNWS, snowMask));
float trackD = saturate(TrackOut.a * TrackStr);
outN = normalize(lerp(outN, TrackOut.rgb, trackD * snowMask * 0.9));
return outN;
"""

sw_norm_node = make_custom(
    m_sw, "SidewalkNormalWS", unreal.CustomMaterialOutputType.CMOT_FLOAT3, sw_norm_hlsl,
    ["WPos", "VNorm", "SlabNorm", "SnowNorm", "TileCm", "SnowAmt", "TrackOut", "TrackStr"],
    100, 220
)
for inp, src in [
    ("WPos", sw_wpos), ("VNorm", sw_vnorm), ("SlabNorm", sw_n), ("SnowNorm", sw_sn),
    ("TileCm", sw_tile), ("SnowAmt", sw_snow_amt), ("TrackOut", sw_track), ("TrackStr", sw_track_str)
]:
    mel.connect_material_expressions(src, "", sw_norm_node, inp)

sw_wpo_hlsl = """
float n1 = sin(WPos.x * 0.0045 + cos(WPos.y * 0.0052)) * 0.5 + 0.5;
float n2 = sin(WPos.x * 0.017 - WPos.y * 0.019 + n1 * 2.5) * 0.5 + 0.5;
float lift = SnowThick * saturate(VNorm.z * 2.0) * SnowAmt * (0.55 + 0.45 * n2);
return float3(0.0, 0.0, lift);
"""
sw_wpo_node = make_custom(
    m_sw, "SidewalkSnowWPO", unreal.CustomMaterialOutputType.CMOT_FLOAT3, sw_wpo_hlsl,
    ["WPos", "VNorm", "SnowAmt", "SnowThick"], 100, 460
)
for inp, src in [("WPos", sw_wpos), ("VNorm", sw_vnorm), ("SnowAmt", sw_snow_amt), ("SnowThick", sw_thick)]:
    mel.connect_material_expressions(src, "", sw_wpo_node, inp)

sw_rgb = mel.create_material_expression(m_sw, unreal.MaterialExpressionComponentMask, 340, -140)
sw_rgb.set_editor_property("r", True); sw_rgb.set_editor_property("g", True); sw_rgb.set_editor_property("b", True); sw_rgb.set_editor_property("a", False)
mel.connect_material_expressions(sw_col_node, "", sw_rgb, "")
sw_a = mel.create_material_expression(m_sw, unreal.MaterialExpressionComponentMask, 340, -20)
sw_a.set_editor_property("r", False); sw_a.set_editor_property("g", False); sw_a.set_editor_property("b", False); sw_a.set_editor_property("a", True)
mel.connect_material_expressions(sw_col_node, "", sw_a, "")

mel.connect_material_property(sw_rgb, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(sw_a, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(sw_norm_node, "", unreal.MaterialProperty.MP_NORMAL)
mel.connect_material_property(sw_wpo_node, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)

mel.recompile_material(m_sw)
eal.save_loaded_asset(m_sw, False)

mi_sw = create_or_load_mi(DEST_MAT_PATH, "MI_Buergersteig_Winter", m_sw)
mel.set_material_instance_scalar_parameter_value(mi_sw, "SlabTileCm", 200.0)
mel.set_material_instance_scalar_parameter_value(mi_sw, "SnowAmount", 0.88)
mel.set_material_instance_scalar_parameter_value(mi_sw, "SnowThicknessCm", 3.0)
eal.save_loaded_asset(mi_sw, False)
print("Created M_Buergersteig_Winter & MI_Buergersteig_Winter")

# ==================================================================
# 4. M_Dach_Winter_ThickSnow (Thick Pillowy Roof Snow + Smooth WPO Lift + PBR Tiles underneath)
# ==================================================================
t_roof_d = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_roof_tiles_diff")
t_roof_n = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_roof_tiles_nor_dx")
t_roof_r = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_roof_tiles_rough")
t_roof_ao = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_roof_tiles_ao")
t_asp_d = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_asphalt_diff")
t_asp_n = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_asphalt_nor_dx")
t_asp_r = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_asphalt_rough")
t_asp_ao = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_asphalt_ao")

m_roof = create_or_reset_material(DEST_MAT_PATH, "M_Dach_Winter_ThickSnow")
m_roof.set_editor_property("tangent_space_normal", False)

rf_wpos = mel.create_material_expression(m_roof, unreal.MaterialExpressionWorldPosition, -800, -400)
rf_vnorm = mel.create_material_expression(m_roof, unreal.MaterialExpressionVertexNormalWS, -800, -280)
rf_uv = mel.create_material_expression(m_roof, unreal.MaterialExpressionTextureCoordinate, -800, -160)

rf_td = make_tex_obj_param(m_roof, "BaseColorTex", t_roof_d, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, -900, -20)
rf_tn = make_tex_obj_param(m_roof, "NormalTex", t_roof_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -900, 140)
rf_tr = make_tex_obj_param(m_roof, "RoughnessTex", t_roof_r, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 300)
rf_tao = make_tex_obj_param(m_roof, "AOTex", t_roof_ao, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 460)
rf_sn = make_tex_obj_param(m_roof, "SnowNormTex", textures["T_Schnee_Dick_N"], unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -900, 620)
rf_sr = make_tex_obj_param(m_roof, "SnowRoughTex", textures["T_Schnee_Dick_R"], unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 780)

rf_uvs = make_scalar(m_roof, "UVScale", 0.42, -550, -340)
rf_rmul = make_scalar(m_roof, "RoughnessMul", 0.82, -550, -260)
rf_snow_amt = make_scalar(m_roof, "SnowAmount", 0.95, -550, -180)
rf_snow_thr = make_scalar(m_roof, "SnowThreshold", 0.36, -550, -100)
rf_snow_con = make_scalar(m_roof, "SnowContrast", 5.5, -550, -20)
rf_snow_thick = make_scalar(m_roof, "SnowThicknessCm", 9.0, -550, 60)
rf_tint = make_vector(m_roof, "Tint", (0.86, 0.32, 0.22, 1.0), -550, 160)
rf_scol = make_vector(m_roof, "SnowColor", (0.88, 0.92, 0.98, 1.0), -550, 280)

rf_col_hlsl = """
float3 n = normalize(VNorm);
float2 uv = UV0 * UVScale;
float3 baseC = Texture2DSample(BaseTex, BaseTexSampler, uv).rgb * Tint.rgb;
float baseR = saturate(Texture2DSample(RoughTex, RoughTexSampler, uv).r * RoughMul);
float baseAO = Texture2DSample(AOTex, AOTexSampler, uv).r;

// Large wind-drift variation on roofs so snow looks naturally deep & organic
float drift1 = sin(WPos.x * 0.004 + cos(WPos.y * 0.0045)) * 0.5 + 0.5;
float drift2 = sin(WPos.x * 0.015 - WPos.y * 0.013) * 0.5 + 0.5;
float drift = drift1 * 0.65 + drift2 * 0.35;

float snowMask = saturate((n.z - SnowThr + (drift - 0.45) * 0.20) * SnowCon) * SnowAmt;
float2 snowUV = WPos.xy / 420.0;
float snowR = Texture2DSample(SnowRough, SnowRoughSampler, snowUV).r;

// Subtle warm/cool pillow shading on thick snow drifts
float3 snowC = SnowCol.rgb * lerp(0.93, 1.05, drift);
float3 col = lerp(baseC * baseAO, snowC, snowMask);
float rough = lerp(baseR, snowR, snowMask);
return float4(col, rough);
"""

rf_col_node = make_custom(
    m_roof, "RoofColorRough", unreal.CustomMaterialOutputType.CMOT_FLOAT4, rf_col_hlsl,
    ["WPos", "VNorm", "UV0", "BaseTex", "RoughTex", "AOTex", "SnowRough",
     "UVScale", "RoughMul", "SnowAmt", "SnowThr", "SnowCon", "Tint", "SnowCol"],
    100, -100
)
for inp, src in [
    ("WPos", rf_wpos), ("VNorm", rf_vnorm), ("UV0", rf_uv), ("BaseTex", rf_td),
    ("RoughTex", rf_tr), ("AOTex", rf_tao), ("SnowRough", rf_sr),
    ("UVScale", rf_uvs), ("RoughMul", rf_rmul), ("SnowAmt", rf_snow_amt),
    ("SnowThr", rf_snow_thr), ("SnowCon", rf_snow_con), ("Tint", rf_tint), ("SnowCol", rf_scol)
]:
    mel.connect_material_expressions(src, "", rf_col_node, inp)

rf_norm_hlsl = """
float3 n = normalize(VNorm);
float2 uv = UV0 * UVScale;
float3 bn = Texture2DSample(NormTex, NormTexSampler, uv).xyz;
float3 baseNWS = normalize(float3(bn.x * 0.65 + n.x, bn.y * 0.65 + n.y, n.z));

float drift1 = sin(WPos.x * 0.004 + cos(WPos.y * 0.0045)) * 0.5 + 0.5;
float drift2 = sin(WPos.x * 0.015 - WPos.y * 0.013) * 0.5 + 0.5;
float drift = drift1 * 0.65 + drift2 * 0.35;
float snowMask = saturate((n.z - SnowThr + (drift - 0.45) * 0.20) * SnowCon) * SnowAmt;

// Thick pillowy snow normal hides sharp roof tiles beneath thick snow
float2 snowUV = WPos.xy / 420.0;
float3 sn = Texture2DSample(SnowNorm, SnowNormSampler, snowUV).xyz;
float3 snowNWS = normalize(float3(sn.x * 1.15 + n.x, sn.y * 1.15 + n.y, max(n.z, 0.25)));
return normalize(lerp(baseNWS, snowNWS, snowMask));
"""

rf_norm_node = make_custom(
    m_roof, "RoofNormalWS", unreal.CustomMaterialOutputType.CMOT_FLOAT3, rf_norm_hlsl,
    ["WPos", "VNorm", "UV0", "NormTex", "SnowNorm", "UVScale", "SnowAmt", "SnowThr", "SnowCon"],
    100, 220
)
for inp, src in [
    ("WPos", rf_wpos), ("VNorm", rf_vnorm), ("UV0", rf_uv), ("NormTex", rf_tn), ("SnowNorm", rf_sn),
    ("UVScale", rf_uvs), ("SnowAmt", rf_snow_amt), ("SnowThr", rf_snow_thr), ("SnowCon", rf_snow_con)
]:
    mel.connect_material_expressions(src, "", rf_norm_node, inp)

# Smooth upward Z snow thickness WPO (gated so vertical edges/chimneys never tear)
rf_wpo_hlsl = """
float3 n = normalize(VNorm);
float drift1 = sin(WPos.x * 0.004 + cos(WPos.y * 0.0045)) * 0.5 + 0.5;
float upMask = saturate((n.z - 0.28) * 2.8) * SnowAmt;
float zLift = SnowThick * upMask * (0.72 + 0.38 * drift1);
return float3(0.0, 0.0, zLift);
"""
rf_wpo_node = make_custom(
    m_roof, "RoofSnowWPO", unreal.CustomMaterialOutputType.CMOT_FLOAT3, rf_wpo_hlsl,
    ["WPos", "VNorm", "SnowAmt", "SnowThick"], 100, 460
)
for inp, src in [("WPos", rf_wpos), ("VNorm", rf_vnorm), ("SnowAmt", rf_snow_amt), ("SnowThick", rf_snow_thick)]:
    mel.connect_material_expressions(src, "", rf_wpo_node, inp)

rf_rgb = mel.create_material_expression(m_roof, unreal.MaterialExpressionComponentMask, 340, -140)
rf_rgb.set_editor_property("r", True); rf_rgb.set_editor_property("g", True); rf_rgb.set_editor_property("b", True); rf_rgb.set_editor_property("a", False)
mel.connect_material_expressions(rf_col_node, "", rf_rgb, "")
rf_a = mel.create_material_expression(m_roof, unreal.MaterialExpressionComponentMask, 340, -20)
rf_a.set_editor_property("r", False); rf_a.set_editor_property("g", False); rf_a.set_editor_property("b", False); rf_a.set_editor_property("a", True)
mel.connect_material_expressions(rf_col_node, "", rf_a, "")

mel.connect_material_property(rf_rgb, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(rf_a, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(rf_norm_node, "", unreal.MaterialProperty.MP_NORMAL)
mel.connect_material_property(rf_wpo_node, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)

mel.recompile_material(m_roof)
eal.save_loaded_asset(m_roof, False)

# Create 6 roof Material Instances
roof_cfgs = [
    ("MI_Dach_Ziegel_Rot_Winter",    (0.86, 0.32, 0.22, 1.0), 0.42, 0.82, 0.95, 0.36, 9.0,  False),
    ("MI_Dach_Ziegel_Braun_Winter",  (0.56, 0.32, 0.22, 1.0), 0.42, 0.84, 0.95, 0.36, 9.0,  False),
    ("MI_Dach_Schiefer_Winter",      (0.24, 0.26, 0.30, 1.0), 0.48, 0.68, 0.94, 0.38, 8.5,  False),
    ("MI_Dach_Flach_Bitumen_Winter", (0.45, 0.45, 0.46, 1.0), 0.35, 0.95, 0.97, 0.30, 13.0, True),
    ("MI_Schule_Dach_Schiefer_Winter",(0.25, 0.26, 0.29, 1.0),0.55, 0.72, 0.95, 0.38, 9.0,  False),
    ("MI_Netto_Flachdach_Winter",    (0.24, 0.25, 0.27, 1.0), 0.45, 0.90, 0.97, 0.30, 13.0, True),
]
roof_mis = {}
for name, tint, uvs, rmul, samt, sthr, thick, is_flat in roof_cfgs:
    mi = create_or_load_mi(DEST_MAT_PATH, name, m_roof)
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint))
    mel.set_material_instance_scalar_parameter_value(mi, "UVScale", uvs)
    mel.set_material_instance_scalar_parameter_value(mi, "RoughnessMul", rmul)
    mel.set_material_instance_scalar_parameter_value(mi, "SnowAmount", samt)
    mel.set_material_instance_scalar_parameter_value(mi, "SnowThreshold", sthr)
    mel.set_material_instance_scalar_parameter_value(mi, "SnowThicknessCm", thick)
    if is_flat:
        mel.set_material_instance_texture_parameter_value(mi, "BaseColorTex", t_asp_d)
        mel.set_material_instance_texture_parameter_value(mi, "NormalTex", t_asp_n)
        mel.set_material_instance_texture_parameter_value(mi, "RoughnessTex", t_asp_r)
        mel.set_material_instance_texture_parameter_value(mi, "AOTex", t_asp_ao)
    eal.save_loaded_asset(mi, False)
    roof_mis[name] = mi
print(f"Created M_Dach_Winter_ThickSnow & {len(roof_mis)} roof MIs")

# ==================================================================
# 5. Upgrade MI_Landscape_SektorC + add pillowy Snow Relief Normal to M_Landscape_SektorC
#    (Zero Landscape WPO so terrain NEVER clips through roads/sidewalks; RT_SnowTracks stays 100% intact!)
# ==================================================================
mi_land = unreal.load_asset("/Game/SektorC/Materials/MI_Landscape_SektorC")
m_land = unreal.load_asset("/Game/SektorC/Materials/M_Landscape_SektorC")
if mi_land:
    mel.set_material_instance_scalar_parameter_value(mi_land, "SnowAmount", 0.94)
    mel.set_material_instance_scalar_parameter_value(mi_land, "RoughnessMultiplier", 0.91)
    mel.set_material_instance_scalar_parameter_value(mi_land, "SnowTrackStrength", 1.0)
    eal.save_loaded_asset(mi_land, False)
    print("Updated MI_Landscape_SektorC: SnowAmount=0.94, RoughnessMultiplier=0.91")

if m_land:
    existing_sc = [str(n) for n in mel.get_scalar_parameter_names(m_land)]
    if "SnowDriftRelief" not in existing_sc:
        old_nm_node = mel.get_material_property_input_node(m_land, unreal.MaterialProperty.MP_NORMAL)
        old_nm_out = mel.get_material_property_input_node_output_name(m_land, unreal.MaterialProperty.MP_NORMAL)
        if old_nm_node:
            X0, Y0 = 2000, 300
            l_wpos = mel.create_material_expression(m_land, unreal.MaterialExpressionWorldPosition, X0 - 400, Y0 - 120)
            l_sn = make_tex_obj(m_land, textures["T_Schnee_Dick_N"], unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, X0 - 400, Y0 + 40)
            l_rel = make_scalar(m_land, "SnowDriftRelief", 0.72, X0 - 400, Y0 + 200)
            # Blend pillowy snow normal onto existing tangent-space normal
            l_hlsl = """
float2 uv1 = WPos.xy / 520.0;
float2 uv2 = WPos.xy / 1450.0;
float3 s1 = Texture2DSample(SnowN, SnowNSampler, uv1).xyz;
float3 s2 = Texture2DSample(SnowN, SnowNSampler, uv2).xyz;
float3 sn = normalize(float3(s1.x * 0.65 + s2.x * 0.55, s1.y * 0.65 + s2.y * 0.55, 1.0));
return normalize(float3(OrigN.xy + sn.xy * Relief, OrigN.z));
"""
            l_cust = make_custom(m_land, "LandscapeSnowDriftNormal", unreal.CustomMaterialOutputType.CMOT_FLOAT3,
                                 l_hlsl, ["OrigN", "WPos", "SnowN", "Relief"], X0, Y0)
            mel.connect_material_expressions(old_nm_node, old_nm_out, l_cust, "OrigN")
            mel.connect_material_expressions(l_wpos, "", l_cust, "WPos")
            mel.connect_material_expressions(l_sn, "", l_cust, "SnowN")
            mel.connect_material_expressions(l_rel, "", l_cust, "Relief")
            mel.connect_material_property(l_cust, "", unreal.MaterialProperty.MP_NORMAL)
            mel.recompile_material(m_land)
            eal.save_loaded_asset(m_land, False)
            print("Added LandscapeSnowDriftNormal to M_Landscape_SektorC (SnowTracks preserved!)")
    else:
        print("M_Landscape_SektorC already has SnowDriftRelief")

# ==================================================================
# 6. Assign Winter_v2 materials to L_Schlossberg actors (leaving original assets untouched)
# ==================================================================
assigned_counts = {"curb": 0, "sidewalk": 0, "roofs": 0}
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if lbl == "SektorC_SnowTrackManager":
        # Gently deepen apparent snow track depth from 6.0 -> 8.5 cm to match thicker snow
        try:
            cur_d = a.get_editor_property("snow_depth_cm")
            a.set_editor_property("snow_depth_cm", 8.5)
            print(f"SektorC_SnowTrackManager snow_depth_cm: {cur_d} -> 8.5")
        except Exception as ex:
            print("SnowTrackManager depth prop note:", ex)
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    for c in comps:
        if lbl == "SM_Strassen_Buergersteige_v6":
            c.set_material(0, mi_curb)
            c.set_material(1, mi_sw)
            assigned_counts["curb"] += 1
            assigned_counts["sidewalk"] += 1
        elif lbl == "SM_Gebaeude_v6_Daecher":
            c.set_material(0, roof_mis["MI_Dach_Ziegel_Rot_Winter"])
            c.set_material(1, roof_mis["MI_Dach_Ziegel_Braun_Winter"])
            c.set_material(2, roof_mis["MI_Dach_Schiefer_Winter"])
            c.set_material(3, roof_mis["MI_Dach_Flach_Bitumen_Winter"])
            assigned_counts["roofs"] += 4
        elif lbl == "SM_Landmark_Schlossschule":
            c.set_material(8, roof_mis["MI_Schule_Dach_Schiefer_Winter"])
            assigned_counts["roofs"] += 1
        elif lbl == "SM_Landmark_Netto":
            c.set_material(11, roof_mis["MI_Netto_Flachdach_Winter"])
            assigned_counts["roofs"] += 1

print("ASSIGNED:", assigned_counts)

# Save current level & all dirty packages
les.save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_pkgs = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"DONE in {time.time()-t0:.1f}s | dirty_content={len(dirty_pkgs)}, dirty_maps={len(dirty_maps)}")

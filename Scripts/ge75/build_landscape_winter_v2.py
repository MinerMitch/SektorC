
import unreal, time

t0 = time.time()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

DEST_MAT = "/Game/SektorC/Materials/Winter_v2"
DEST_TEX = "/Game/SektorC/Textures/Winter_v2"

# Load required textures & MPC/RT
t_grass_d = unreal.load_asset(f"{DEST_TEX}/T_Wiese_Winter_D")
t_grass_n = unreal.load_asset(f"{DEST_TEX}/T_Wiese_Winter_N")
t_grass_r = unreal.load_asset(f"{DEST_TEX}/T_Wiese_Winter_R")
t_grass_h = unreal.load_asset(f"{DEST_TEX}/T_Wiese_Winter_H")
t_snow_d  = unreal.load_asset(f"{DEST_TEX}/T_Wiese_Schnee_D")
t_snow_n  = unreal.load_asset(f"{DEST_TEX}/T_Wiese_Schnee_N")
t_snow_r  = unreal.load_asset(f"{DEST_TEX}/T_Wiese_Schnee_R")
mpc_tracks = unreal.load_asset("/Game/SektorC/Materials/MPC_SnowTracks")
rt_tracks  = unreal.load_asset("/Game/SektorC/Materials/RT_SnowTracks")

assert all([t_grass_d, t_grass_n, t_grass_r, t_grass_h, t_snow_d, t_snow_n, t_snow_r, mpc_tracks, rt_tracks]), "Missing required assets!"

# Create or load M_Landscape_Winter_v2
mat_path = f"{DEST_MAT}/M_Landscape_Winter_v2"
if eal.does_asset_exist(mat_path):
    mat = unreal.load_asset(mat_path)
else:
    mat = asset_tools.create_asset("M_Landscape_Winter_v2", DEST_MAT, unreal.Material, unreal.MaterialFactoryNew())
assert mat is not None, "Failed to create M_Landscape_Winter_v2"

mel.delete_all_material_expressions(mat)
mat.set_editor_property("tangent_space_normal", False)

def make_custom(m, desc, out_type, code, input_names, x, y):
    c = mel.create_material_expression(m, unreal.MaterialExpressionCustom, x, y)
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

def make_scalar(m, name, val, x, y):
    n = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
    n.set_editor_property("parameter_name", name)
    n.set_editor_property("default_value", float(val))
    return n

def make_tex_obj_param(m, name, tex, sampler_type, x, y):
    n = mel.create_material_expression(m, unreal.MaterialExpressionTextureObjectParameter, x, y)
    n.set_editor_property("parameter_name", name)
    n.set_editor_property("texture", tex)
    n.set_editor_property("sampler_type", sampler_type)
    return n

def make_tex_obj(m, tex, sampler_type, x, y):
    n = mel.create_material_expression(m, unreal.MaterialExpressionTextureObject, x, y)
    n.set_editor_property("texture", tex)
    n.set_editor_property("sampler_type", sampler_type)
    return n

def make_mask(m, r, g, b, a, x, y):
    mk = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, x, y)
    mk.set_editor_property("r", r)
    mk.set_editor_property("g", g)
    mk.set_editor_property("b", b)
    mk.set_editor_property("a", a)
    return mk

# Core world inputs
wpos = mel.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, -1200, -400)
camv = mel.create_material_expression(mat, unreal.MaterialExpressionCameraVectorWS, -1200, -280)
nrmw = mel.create_material_expression(mat, unreal.MaterialExpressionVertexNormalWS, -1200, -160)
mpc_tr = mel.create_material_expression(mat, unreal.MaterialExpressionCollectionParameter, -1200, -40)
mpc_tr.set_editor_property("collection", mpc_tracks)
mpc_tr.set_editor_property("parameter_name", "TrackOrigin")

# Texture Object Parameters (allow easy overrides in MI)
tx_gd = make_tex_obj_param(mat, "GrassDiffuseTex",   t_grass_d, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR,        -1200, 120)
tx_gn = make_tex_obj_param(mat, "GrassNormalTex",    t_grass_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL,       -1200, 260)
tx_gr = make_tex_obj_param(mat, "GrassRoughnessTex", t_grass_r, unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE,    -1200, 400)
tx_gh = make_tex_obj_param(mat, "GrassHeightTex",    t_grass_h, unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE,    -1200, 540)
tx_sd = make_tex_obj_param(mat, "SnowDiffuseTex",    t_snow_d,  unreal.MaterialSamplerType.SAMPLERTYPE_COLOR,        -1200, 680)
tx_sn = make_tex_obj_param(mat, "SnowNormalTex",     t_snow_n,  unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL,       -1200, 820)
tx_sr = make_tex_obj_param(mat, "SnowRoughnessTex",  t_snow_r,  unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE,    -1200, 960)
tx_tr = make_tex_obj(mat, rt_tracks, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR, -1200, 1100)

# Scalar parameters (preserve all 5 legacy names + clean new tuning controls)
p_tiling     = make_scalar(mat, "GlobalTiling",        1.0,  -880, -360)
p_snow_amt   = make_scalar(mat, "SnowAmount",          0.74, -880, -280)
p_rough_mul  = make_scalar(mat, "RoughnessMultiplier", 0.95, -880, -200)
p_track_str  = make_scalar(mat, "SnowTrackStrength",   1.65, -880, -120)
p_drift_rel  = make_scalar(mat, "SnowDriftRelief",     0.92, -880, -40)
p_detail_m   = make_scalar(mat, "DetailTileMeters",    2.6,  -880,  40)
p_macro_m    = make_scalar(mat, "MacroTileMeters",    14.5,  -880, 120)
p_snow_m     = make_scalar(mat, "SnowTileMeters",      3.8,  -880, 200)
p_slope_str  = make_scalar(mat, "SlopeGrassStrength",  0.52, -880, 280)
p_h_contrast = make_scalar(mat, "HeightContrast",      0.22, -880, 360)

# 1. 4-step POM SnowTrackRelief (100% compatible with RT_SnowTracks & MPC_SnowTracks)
SNOWTRACK_POM_HLSL = r"""
float worldSize = max(TrackOrigin.z, 100.0);
float snowDepth = max(TrackOrigin.w, 12.0);
float dist = length(WorldPos.xy - TrackOrigin.xy);
float fade = saturate((worldSize * 0.475 - dist) / (worldSize * 0.09));
if (fade <= 0.001) return float4(0.0, 0.0, 0.0, 0.0);

float2 baseUV = WorldPos.xy / worldSize;
float2 viewDir = CamVecWS.xy / max(CamVecWS.z, 0.30);
float maxPar = (snowDepth * 1.15) / worldSize;

float2 uv = frac(baseUV);
for (int i = 0; i < 4; ++i)
{
    float4 c = Texture2DSample(TrackTex, TrackTexSampler, uv);
    float h = (c.g * 0.48 - c.r * 1.05) * fade;
    uv = frac(baseUV - viewDir * (h * maxPar));
}

float du = 1.45 / 1024.0;
float4 sC = Texture2DSample(TrackTex, TrackTexSampler, uv);
float4 sL = Texture2DSample(TrackTex, TrackTexSampler, frac(uv + float2(-du, 0.0)));
float4 sR = Texture2DSample(TrackTex, TrackTexSampler, frac(uv + float2( du, 0.0)));
float4 sD = Texture2DSample(TrackTex, TrackTexSampler, frac(uv + float2(0.0, -du)));
float4 sU = Texture2DSample(TrackTex, TrackTexSampler, frac(uv + float2(0.0,  du)));

float hL = (sL.g * 0.58 - sL.r * 1.25) * fade;
float hR = (sR.g * 0.58 - sR.r * 1.25) * fade;
float hD = (sD.g * 0.58 - sD.r * 1.25) * fade;
float hU = (sU.g * 0.58 - sU.r * 1.25) * fade;

float reliefScale = snowDepth * 0.38 * max(TrackStrength * 0.65, 0.25);
float dHdX = (hR - hL) * reliefScale;
float dHdY = (hU - hD) * reliefScale;
float3 nWS = normalize(float3(-dHdX, -dHdY, 1.0));

float depthOut = saturate(sC.r * fade);
float rimOut   = saturate(sC.g * fade);
return float4(nWS.x, nWS.y, rimOut, depthOut);
"""

c_track = make_custom(
    mat, "SnowTrackReliefPOM", unreal.CustomMaterialOutputType.CMOT_FLOAT4, SNOWTRACK_POM_HLSL,
    ["TrackTex", "WorldPos", "TrackOrigin", "CamVecWS", "TrackStrength"],
    -520, 880
)
mel.connect_material_expressions(tx_tr, "", c_track, "TrackTex")
mel.connect_material_expressions(wpos, "", c_track, "WorldPos")
mel.connect_material_expressions(mpc_tr, "", c_track, "TrackOrigin")
mel.connect_material_expressions(camv, "", c_track, "CamVecWS")
mel.connect_material_expressions(p_track_str, "", c_track, "TrackStrength")

# 2. Multi-Scale Anti-Tiling Winter Meadow + HeightLerp Snow Color & Roughness (returns float4(R, G, B, Roughness))
MEADOW_COL_HLSL = r"""
float2 wp = WorldPos.xy;

// Rotated multi-scale UVs (anti-tiling: 2.6m detail + 14.5m rotated 37 deg macro)
float sDet = GlobalTiling / max(DetailTileMeters * 100.0, 20.0);
float sMac = GlobalTiling / max(MacroTileMeters  * 100.0, 100.0);
float sSn1 = GlobalTiling / max(SnowTileMeters   * 100.0, 40.0);
float sSn2 = sSn1 * 0.21;

float2 uvG1 = wp * sDet;
float c37 = 0.7986355, s37 = 0.6018150;
float2 uvG2 = float2(wp.x * c37 - wp.y * s37, wp.x * s37 + wp.y * c37) * sMac + float2(0.37, 0.71);

float2 uvS1 = wp * sSn1;
float c29 = 0.8746197, s29 = -0.4848096;
float2 uvS2 = float2(wp.x * c29 - wp.y * s29, wp.x * s29 + wp.y * c29) * sSn2 + float2(0.61, 0.23);

// Smooth low-frequency world-space organic variation (no grid repetition at 20m..90m scales)
float mWave1 = sin(wp.x * 0.00023 + sin(wp.y * 0.00019) * 1.7) * 0.5 + 0.5;
float mWave2 = cos(wp.y * 0.00031 - cos(wp.x * 0.00027) * 1.4) * 0.5 + 0.5;
float mWave3 = sin((wp.x * 0.71 + wp.y * 0.70) * 0.00011 + cos((wp.x - wp.y) * 0.00009) * 2.1) * 0.5 + 0.5;
float macroOrganic = saturate(mWave1 * 0.42 + mWave2 * 0.35 + mWave3 * 0.23);

// Sample grass diffuse, roughness, height at 2 scales
float3 gD1 = Texture2DSample(GrassD, GrassDSampler, uvG1).rgb;
float3 gD2 = Texture2DSample(GrassD, GrassDSampler, uvG2).rgb;
float  gR1 = Texture2DSample(GrassR, GrassRSampler, uvG1).r;
float  gR2 = Texture2DSample(GrassR, GrassRSampler, uvG2).r;
float  gH1 = Texture2DSample(GrassH, GrassHSampler, uvG1).r;
float  gH2 = Texture2DSample(GrassH, GrassHSampler, uvG2).r;

// Blend near & macro cleanly with organic mask so near stays crisp & far never tiles
float macroMix = saturate(0.28 + macroOrganic * 0.32);
float3 grassCol = lerp(gD1, gD2, macroMix);
float  grassRgh = lerp(gR1, gR2, macroMix);
float  grassH   = saturate(gH1 * 0.68 + gH2 * 0.32);

// Low-frequency natural winter turf tint modulation (dormant ochre-olive vs mossy brown vs frosty patches)
float3 tintWarm  = float3(1.06, 1.00, 0.90);
float3 tintMoss  = float3(0.84, 0.90, 0.82);
float3 tintFrost = float3(0.96, 1.00, 1.06);
float3 macroTint = lerp(tintMoss, tintWarm, mWave1);
macroTint = lerp(macroTint, tintFrost, smoothstep(0.60, 0.95, mWave3) * 0.35);
grassCol *= macroTint;

// Sample drifted meadow snow at 2 scales
float3 sD1 = Texture2DSample(SnowD, SnowDSampler, uvS1).rgb;
float3 sD2 = Texture2DSample(SnowD, SnowDSampler, uvS2).rgb;
float  sR1 = Texture2DSample(SnowR, SnowRSampler, uvS1).r;
float  sR2 = Texture2DSample(SnowR, SnowRSampler, uvS2).r;

float3 snowCol = lerp(sD1, sD2, 0.42);
float  snowRgh = lerp(sR1, sR2, 0.42);

// Subtle pillowy wind-drift shading modulation
float driftWave = saturate(mWave2 * 0.55 + mWave3 * 0.45);
float3 snowShade = lerp(float3(0.84, 0.89, 0.96), float3(1.01, 1.02, 1.03), driftWave);
snowCol = saturate(snowCol * lerp(float3(1.0, 1.0, 1.0), snowShade, saturate(DriftRelief * 0.65)));

// HeightLerp + Slope + Macro Wind-Drift Snow Mask
// Hollows (low grassH) fill with snow first; tall tufts & steeper slopes poke through naturally!
float slopeFactor = saturate((1.0 - saturate(NrmWS.z)) * 4.5);
float windDriftOffset = (macroOrganic - 0.5) * 0.34;
float snowLevel = SnowAmount + windDriftOffset - slopeFactor * SlopeGrassStrength;
float snowMask  = saturate((snowLevel - grassH * 0.86) / max(HeightContrast, 0.05));

// Subtle frosted grass-tip transition band right at snow edge
float frostBand = saturate(1.0 - abs(snowMask - 0.35) * 3.0) * saturate(SnowAmount * 1.2);
float3 frostedGrass = lerp(grassCol, grassCol * 0.65 + float3(0.32, 0.35, 0.40), frostBand * 0.55);

float3 col = lerp(frostedGrass, snowCol, snowMask);
float  rgh = lerp(grassRgh, snowRgh, snowMask);

// Apply RT_SnowTracks (footprints & tire ruts)
float rimOut   = saturate(TrackRelief.z);
float depthOut = saturate(TrackRelief.w);
float trackVis = saturate(snowMask * 0.85 + 0.15);

float trackShadow = saturate(pow(depthOut, 0.68) * TrackStrength * 0.85) * trackVis;
float3 deepSnowCavity = float3(0.32, 0.38, 0.48);
float3 crushedTurf    = lerp(deepSnowCavity, grassCol * 0.58 + float3(0.06, 0.07, 0.09), 0.55);

col = lerp(col, float3(0.97, 0.98, 1.00), rimOut * 0.55 * snowMask);
col = lerp(col, deepSnowCavity, saturate(trackShadow * 0.72));
col = lerp(col, crushedTurf, smoothstep(0.55, 0.95, depthOut) * 0.65 * trackVis);

rgh = lerp(rgh, 0.92, rimOut * 0.45 * snowMask);
rgh = lerp(rgh, 0.38, saturate(depthOut * 1.1) * trackVis);
rgh = saturate(rgh * RoughnessMultiplier);

return float4(col, rgh);
"""

c_col = make_custom(
    mat, "MeadowColorRoughness", unreal.CustomMaterialOutputType.CMOT_FLOAT4, MEADOW_COL_HLSL,
    ["WorldPos", "NrmWS", "GrassD", "GrassR", "GrassH", "SnowD", "SnowR", "TrackRelief",
     "GlobalTiling", "DetailTileMeters", "MacroTileMeters", "SnowTileMeters",
     "SnowAmount", "SlopeGrassStrength", "HeightContrast", "DriftRelief",
     "TrackStrength", "RoughnessMultiplier"],
    -180, -40
)
for nm, node in [
    ("WorldPos", wpos), ("NrmWS", nrmw),
    ("GrassD", tx_gd), ("GrassR", tx_gr), ("GrassH", tx_gh),
    ("SnowD", tx_sd), ("SnowR", tx_sr), ("TrackRelief", c_track),
    ("GlobalTiling", p_tiling), ("DetailTileMeters", p_detail_m),
    ("MacroTileMeters", p_macro_m), ("SnowTileMeters", p_snow_m),
    ("SnowAmount", p_snow_amt), ("SlopeGrassStrength", p_slope_str),
    ("HeightContrast", p_h_contrast), ("DriftRelief", p_drift_rel),
    ("TrackStrength", p_track_str), ("RoughnessMultiplier", p_rough_mul),
]:
    mel.connect_material_expressions(node, "", c_col, nm)

# 3. Multi-Scale World-Space Normal (STRICTLY using UnpackNormalMap on BC5 TC_Normalmap!)
MEADOW_NRM_HLSL = r"""
float2 wp = WorldPos.xy;
float sDet = GlobalTiling / max(DetailTileMeters * 100.0, 20.0);
float sMac = GlobalTiling / max(MacroTileMeters  * 100.0, 100.0);
float sSn1 = GlobalTiling / max(SnowTileMeters   * 100.0, 40.0);
float sSn2 = sSn1 * 0.21;

float2 uvG1 = wp * sDet;
float c37 = 0.7986355, s37 = 0.6018150;
float2 uvG2 = float2(wp.x * c37 - wp.y * s37, wp.x * s37 + wp.y * c37) * sMac + float2(0.37, 0.71);

float2 uvS1 = wp * sSn1;
float c29 = 0.8746197, s29 = -0.4848096;
float2 uvS2 = float2(wp.x * c29 - wp.y * s29, wp.x * s29 + wp.y * c29) * sSn2 + float2(0.61, 0.23);

float mWave1 = sin(wp.x * 0.00023 + sin(wp.y * 0.00019) * 1.7) * 0.5 + 0.5;
float mWave2 = cos(wp.y * 0.00031 - cos(wp.x * 0.00027) * 1.4) * 0.5 + 0.5;
float mWave3 = sin((wp.x * 0.71 + wp.y * 0.70) * 0.00011 + cos((wp.x - wp.y) * 0.00009) * 2.1) * 0.5 + 0.5;
float macroOrganic = saturate(mWave1 * 0.42 + mWave2 * 0.35 + mWave3 * 0.23);

// BC5 Normalmaps: ALWAYS UnpackNormalMap(...)!
float3 gN1 = UnpackNormalMap(Texture2DSample(GrassN, GrassNSampler, uvG1));
float3 gN2r = UnpackNormalMap(Texture2DSample(GrassN, GrassNSampler, uvG2));
// Rotate macro normal back by -37 deg into world XY alignment
float3 gN2 = float3(gN2r.x * c37 + gN2r.y * s37, -gN2r.x * s37 + gN2r.y * c37, gN2r.z);
float3 grassN = normalize(float3(gN1.xy * 0.75 + gN2.xy * 0.45, max(0.35, gN1.z * gN2.z)));

float3 sN1 = UnpackNormalMap(Texture2DSample(SnowN, SnowNSampler, uvS1));
float3 sN2r = UnpackNormalMap(Texture2DSample(SnowN, SnowNSampler, uvS2));
// Rotate macro snow normal back by +29 deg into world XY alignment
float3 sN2 = float3(sN2r.x * c29 + sN2r.y * s29, -sN2r.x * s29 + sN2r.y * c29, sN2r.z);
float driftScale = lerp(0.55, 1.15, saturate(DriftRelief));
float3 snowN = normalize(float3((sN1.xy * 0.65 + sN2.xy * 0.55) * driftScale, max(0.45, sN1.z)));

// Recompute exact same HeightLerp snowMask so normal transition matches albedo 1:1
float gH1 = Texture2DSample(GrassH, GrassHSampler, uvG1).r;
float gH2 = Texture2DSample(GrassH, GrassHSampler, uvG2).r;
float grassH = saturate(gH1 * 0.68 + gH2 * 0.32);

float slopeFactor = saturate((1.0 - saturate(NrmWS.z)) * 4.5);
float windDriftOffset = (macroOrganic - 0.5) * 0.34;
float snowLevel = SnowAmount + windDriftOffset - slopeFactor * SlopeGrassStrength;
float snowMask  = saturate((snowLevel - grassH * 0.86) / max(HeightContrast, 0.05));

float3 detailN = normalize(lerp(grassN, snowN, snowMask));

// Build exact orthonormal landscape basis (T, B, N) from VertexNormalWS
float3 N = normalize(NrmWS);
float3 T = normalize(float3(N.z, 0.0, -N.x));
float3 B = normalize(cross(N, T));
float3 surfWS = normalize(T * detailN.x + B * detailN.y + N * detailN.z);

// Blend POM SnowTrackRelief normal into world-space normal
float rimOut   = saturate(TrackRelief.z);
float depthOut = saturate(TrackRelief.w);
float nx = TrackRelief.x;
float ny = TrackRelief.y;
float nz = sqrt(max(0.02, 1.0 - saturate(nx * nx + ny * ny)));
float3 trN = normalize(float3(nx, ny, nz));
float trMask = saturate(max(depthOut, rimOut) * 2.0) * saturate(snowMask * 0.85 + 0.15);
float3 outN = normalize(lerp(surfWS, normalize(float3(trN.xy * 1.25 + surfWS.xy * 0.30, max(0.15, trN.z))), trMask));

return outN;
"""

c_nrm = make_custom(
    mat, "MeadowWorldNormal", unreal.CustomMaterialOutputType.CMOT_FLOAT3, MEADOW_NRM_HLSL,
    ["WorldPos", "NrmWS", "GrassN", "GrassH", "SnowN", "TrackRelief",
     "GlobalTiling", "DetailTileMeters", "MacroTileMeters", "SnowTileMeters",
     "SnowAmount", "SlopeGrassStrength", "HeightContrast", "DriftRelief"],
    -180, 420
)
for nm, node in [
    ("WorldPos", wpos), ("NrmWS", nrmw),
    ("GrassN", tx_gn), ("GrassH", tx_gh), ("SnowN", tx_sn), ("TrackRelief", c_track),
    ("GlobalTiling", p_tiling), ("DetailTileMeters", p_detail_m),
    ("MacroTileMeters", p_macro_m), ("SnowTileMeters", p_snow_m),
    ("SnowAmount", p_snow_amt), ("SlopeGrassStrength", p_slope_str),
    ("HeightContrast", p_h_contrast), ("DriftRelief", p_drift_rel),
]:
    mel.connect_material_expressions(node, "", c_nrm, nm)

# Connect outputs to Material
mk_rgb = make_mask(mat, True, True, True, False, 140, -60)
mk_rgh = make_mask(mat, False, False, False, True, 140, 40)
mel.connect_material_expressions(c_col, "", mk_rgb, "")
mel.connect_material_expressions(c_col, "", mk_rgh, "")

mel.connect_material_property(mk_rgb, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(mk_rgh, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(c_nrm,  "", unreal.MaterialProperty.MP_NORMAL)

mel.recompile_material(mat)
stats = mel.get_statistics(mat)
print("COMPILED M_Landscape_Winter_v2:", stats)

# Create or update MI_Landscape_Winter_v2
mi_path = f"{DEST_MAT}/MI_Landscape_Winter_v2"
if eal.does_asset_exist(mi_path):
    mi = unreal.load_asset(mi_path)
else:
    mi = asset_tools.create_asset("MI_Landscape_Winter_v2", DEST_MAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
assert mi is not None, "Failed to create MI_Landscape_Winter_v2"

mi.set_editor_property("parent", mat)
mel.set_material_instance_scalar_parameter_value(mi, "GlobalTiling", 1.0)
mel.set_material_instance_scalar_parameter_value(mi, "SnowAmount", 0.74)
mel.set_material_instance_scalar_parameter_value(mi, "RoughnessMultiplier", 0.95)
mel.set_material_instance_scalar_parameter_value(mi, "SnowTrackStrength", 1.65)
mel.set_material_instance_scalar_parameter_value(mi, "SnowDriftRelief", 0.92)
mel.set_material_instance_scalar_parameter_value(mi, "DetailTileMeters", 2.6)
mel.set_material_instance_scalar_parameter_value(mi, "MacroTileMeters", 14.5)
mel.set_material_instance_scalar_parameter_value(mi, "SnowTileMeters", 3.8)
mel.set_material_instance_scalar_parameter_value(mi, "SlopeGrassStrength", 0.52)
mel.set_material_instance_scalar_parameter_value(mi, "HeightContrast", 0.22)
mel.update_material_instance(mi)

# Assign MI_Landscape_Winter_v2 to SC_Landscape_Schlossberg
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ls = None
for a in actor_sub.get_all_level_actors():
    if a.get_actor_label() == "SC_Landscape_Schlossberg":
        ls = a
        break
assert ls is not None, "SC_Landscape_Schlossberg not found!"

ls.modify()
ls.set_editor_property("landscape_material", mi)
# Force landscape material update on components
ls.post_edit_change() if hasattr(ls, "post_edit_change") else None
print("ASSIGNED:", ls.get_actor_label(), "->", ls.get_editor_property("landscape_material").get_path_name())
print(f"DONE in {time.time() - t0:.1f}s")

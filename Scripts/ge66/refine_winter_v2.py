
import unreal, time

t0 = time.time()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

DEST_MAT_PATH = "/Game/SektorC/Materials/Winter_v2"

# Helper to update Custom node HLSL inside an existing material by description
def update_custom_hlsl(mat_path, desc_to_code):
    mat = unreal.load_asset(mat_path)
    assert mat is not None, f"Missing {mat_path}"
    # Find all Custom expressions by traversing or iterating
    # MaterialEditingLibrary doesn't have list_expressions directly, so we check get_material_property_input_node
    # Actually we can rebuild the 3 Winter_v2 materials cleanly — it only takes ~8 seconds total!
    return mat

# Let's cleanly update the HLSL in M_Bordstein_Granit_Winter, M_Buergersteig_Winter, M_Dach_Winter_ThickSnow
# by loading the textures and recreating their expressions cleanly (keeping MIs intact!)
t_gran_d  = unreal.load_asset("/Game/SektorC/Textures/Winter_v2/T_Bordstein_Granit_D")
t_gran_n  = unreal.load_asset("/Game/SektorC/Textures/Winter_v2/T_Bordstein_Granit_N")
t_gran_r  = unreal.load_asset("/Game/SektorC/Textures/Winter_v2/T_Bordstein_Granit_R")
t_gran_ao = unreal.load_asset("/Game/SektorC/Textures/Winter_v2/T_Bordstein_Granit_AO")
t_snow_n  = unreal.load_asset("/Game/SektorC/Textures/Winter_v2/T_Schnee_Dick_N")
t_snow_r  = unreal.load_asset("/Game/SektorC/Textures/Winter_v2/T_Schnee_Dick_R")
t_slab_d  = unreal.load_asset("/Game/SektorC/Textures/Winter_v2/T_Buergersteig_Platten_D")
t_slab_n  = unreal.load_asset("/Game/SektorC/Textures/Winter_v2/T_Buergersteig_Platten_N")
t_slab_r  = unreal.load_asset("/Game/SektorC/Textures/Winter_v2/T_Buergersteig_Platten_R")
rt_tracks = unreal.load_asset("/Game/SektorC/Materials/RT_SnowTracks")
mpc_tracks = unreal.load_asset("/Game/SektorC/Materials/MPC_SnowTracks")
t_roof_d  = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_roof_tiles_diff")
t_roof_n  = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_roof_tiles_nor_dx")
t_roof_r  = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_roof_tiles_rough")
t_roof_ao = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_roof_tiles_ao")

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

# ------------------------------------------------------------------
# 1. Refine M_Bordstein_Granit_Winter (organic texture noise, crisp granite visible, zero seam crack!)
# ------------------------------------------------------------------
m_curb = unreal.load_asset(f"{DEST_MAT_PATH}/M_Bordstein_Granit_Winter")
mel.delete_all_material_expressions(m_curb)
m_curb.set_editor_property("tangent_space_normal", False)

track_c, wpos_c = add_snow_track_custom(m_curb, -300, 600)
vnorm_c = mel.create_material_expression(m_curb, unreal.MaterialExpressionVertexNormalWS, -600, -100)
p_gd  = make_tex_obj_param(m_curb, "GranitDiffTex", t_gran_d, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, -900, -400)
p_gn  = make_tex_obj_param(m_curb, "GranitNormTex", t_gran_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -900, -240)
p_gr  = make_tex_obj_param(m_curb, "GranitRoughTex", t_gran_r, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, -80)
p_gao = make_tex_obj_param(m_curb, "GranitAOTex", t_gran_ao, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 80)
p_sn  = make_tex_obj_param(m_curb, "SnowNormTex", t_snow_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -900, 240)
p_sr  = make_tex_obj_param(m_curb, "SnowRoughTex", t_snow_r, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 400)

p_tile = make_scalar(m_curb, "WorldTileSizeCm", 160.0, -600, -350)
p_snow_amt = make_scalar(m_curb, "SnowAmount", 0.65, -600, -270)
p_snow_thr = make_scalar(m_curb, "SnowThreshold", 0.76, -600, -190)
p_slush = make_scalar(m_curb, "WetSlushStrength", 0.65, -600, -20)
p_track_str = make_scalar(m_curb, "SnowTrackStrength", 0.70, -600, 60)
p_snow_thick = make_scalar(m_curb, "SnowThicknessCm", 0.0, -600, 140)
p_snow_col = make_vector(m_curb, "SnowColor", (0.86, 0.90, 0.96, 1.0), -600, 220)
p_gran_tint = make_vector(m_curb, "GranitTint", (0.95, 0.95, 0.96, 1.0), -600, 340)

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

// Organic 2-scale texture noise (zero periodic sine stripes!)
float2 ruv1 = WPos.xy / 380.0;
float2 ruv2 = float2(WPos.x * 0.72 - WPos.y * 0.69, WPos.x * 0.69 + WPos.y * 0.72) / 1150.0;
float sn1 = Texture2DSample(SnowRough, SnowRoughSampler, ruv1).r;
float sn2 = Texture2DSample(SnowRough, SnowRoughSampler, ruv2).r;
float organicN = saturate((sn1 * 0.55 + sn2 * 0.45 - 0.52) * 3.2 + 0.5);

// Mafia-2 wet/dark slushy lower vertical face
float isSide = 1.0 - saturate(n.z * 2.2);
float slushVar = saturate(0.45 + 0.55 * organicN) * isSide * WetSlush;
float3 wetCol = diff * lerp(1.0, 0.48, slushVar);
wetCol = lerp(wetCol, float3(0.14, 0.13, 0.12), slushVar * 0.25);
float wetRough = lerp(rough, 0.30, slushVar * 0.85);

// Patchy snow cap on top of granite curb so stone texture & joints stay clearly readable!
float topFactor = saturate((n.z - SnowThr) * 8.0);
float snowMask = saturate((organicN - (1.0 - SnowAmt) * 0.82) * 3.2) * topFactor;
float trackDepth = saturate(TrackOut.a * TrackStr);
snowMask *= (1.0 - trackDepth * 0.55);

float3 snowC = SnowCol.rgb * lerp(0.95, 1.03, organicN);
snowC = lerp(snowC, snowC * float3(0.76, 0.82, 0.90), trackDepth * 0.6);

float3 finalCol = lerp(wetCol, snowC, snowMask) * lerp(ao, 1.0, snowMask * 0.80);
float finalRough = lerp(wetRough, sn1, snowMask);
return float4(finalCol, finalRough);
"""

curb_col_node = make_custom(
    m_curb, "CurbColorRough", unreal.CustomMaterialOutputType.CMOT_FLOAT4, curb_col_hlsl,
    ["WPos", "VNorm", "GranitDiff", "GranitRough", "GranitAO", "SnowRough",
     "TileCm", "SnowAmt", "SnowThr", "WetSlush", "TrackOut", "TrackStr", "SnowCol", "GranitTint"],
    100, -100
)
for inp, src in [
    ("WPos", wpos_c), ("VNorm", vnorm_c), ("GranitDiff", p_gd), ("GranitRough", p_gr),
    ("GranitAO", p_gao), ("SnowRough", p_sr), ("TileCm", p_tile), ("SnowAmt", p_snow_amt),
    ("SnowThr", p_snow_thr), ("WetSlush", p_slush), ("TrackOut", track_c), ("TrackStr", p_track_str),
    ("SnowCol", p_snow_col), ("GranitTint", p_gran_tint)
]:
    mel.connect_material_expressions(src, "", curb_col_node, inp)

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

float3 nX = float3(n.x, tnX.x * sign(n.x) + n.y, tnX.y + n.z);
float3 nY = float3(tnY.x + n.x, n.y, tnY.y + n.z);
float3 nZ = float3(tnZ.x + n.x, tnZ.y + n.y, n.z);
float3 granN = normalize(nX * w.x + nY * w.y + nZ * w.z);

float2 ruv1 = WPos.xy / 380.0;
float2 ruv2 = float2(WPos.x * 0.72 - WPos.y * 0.69, WPos.x * 0.69 + WPos.y * 0.72) / 1150.0;
float sn1 = Texture2DSample(SnowRough, SnowRoughSampler, ruv1).r;
float sn2 = Texture2DSample(SnowRough, SnowRoughSampler, ruv2).r;
float organicN = saturate((sn1 * 0.55 + sn2 * 0.45 - 0.52) * 3.2 + 0.5);
float topFactor = saturate((n.z - SnowThr) * 8.0);
float snowMask = saturate((organicN - (1.0 - SnowAmt) * 0.82) * 3.2) * topFactor;

float3 sn = Texture2DSample(SnowNorm, SnowNormSampler, ruv1).xyz;
float3 snowNWS = normalize(float3(sn.x * 0.85 + n.x, sn.y * 0.85 + n.y, max(n.z, 0.2)));

float3 outN = normalize(lerp(granN, snowNWS, snowMask));
float trackD = saturate(TrackOut.a * TrackStr);
outN = normalize(lerp(outN, TrackOut.rgb, trackD * snowMask * 0.85));
return outN;
"""

curb_norm_node = make_custom(
    m_curb, "CurbNormalWS", unreal.CustomMaterialOutputType.CMOT_FLOAT3, curb_norm_hlsl,
    ["WPos", "VNorm", "GranitNorm", "SnowNorm", "SnowRough", "TileCm", "SnowAmt", "SnowThr", "TrackOut", "TrackStr"],
    100, 260
)
for inp, src in [
    ("WPos", wpos_c), ("VNorm", vnorm_c), ("GranitNorm", p_gn), ("SnowNorm", p_sn), ("SnowRough", p_sr),
    ("TileCm", p_tile), ("SnowAmt", p_snow_amt), ("SnowThr", p_snow_thr), ("TrackOut", track_c), ("TrackStr", p_track_str)
]:
    mel.connect_material_expressions(src, "", curb_norm_node, inp)

c_rgb = mel.create_material_expression(m_curb, unreal.MaterialExpressionComponentMask, 340, -140)
c_rgb.set_editor_property("r", True); c_rgb.set_editor_property("g", True); c_rgb.set_editor_property("b", True); c_rgb.set_editor_property("a", False)
mel.connect_material_expressions(curb_col_node, "", c_rgb, "")
c_a = mel.create_material_expression(m_curb, unreal.MaterialExpressionComponentMask, 340, -20)
c_a.set_editor_property("r", False); c_a.set_editor_property("g", False); c_a.set_editor_property("b", False); c_a.set_editor_property("a", True)
mel.connect_material_expressions(curb_col_node, "", c_a, "")

mel.connect_material_property(c_rgb, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(c_a, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(curb_norm_node, "", unreal.MaterialProperty.MP_NORMAL)
# Zero WPO on curb so curb & sidewalk share exact watertight seams!
mel.recompile_material(m_curb)
eal.save_loaded_asset(m_curb, False)

mi_curb = unreal.load_asset(f"{DEST_MAT_PATH}/MI_Bordstein_Granit_Winter")
mel.set_material_instance_scalar_parameter_value(mi_curb, "WorldTileSizeCm", 160.0)
mel.set_material_instance_scalar_parameter_value(mi_curb, "SnowAmount", 0.65)
mel.set_material_instance_scalar_parameter_value(mi_curb, "SnowThreshold", 0.76)
mel.set_material_instance_scalar_parameter_value(mi_curb, "WetSlushStrength", 0.65)
eal.save_loaded_asset(mi_curb, False)

# ------------------------------------------------------------------
# 2. Refine M_Buergersteig_Winter (organic 2-scale texture patches, ZERO sine stripes, zero seam crack!)
# ------------------------------------------------------------------
m_sw = unreal.load_asset(f"{DEST_MAT_PATH}/M_Buergersteig_Winter")
mel.delete_all_material_expressions(m_sw)
m_sw.set_editor_property("tangent_space_normal", False)

sw_track, sw_wpos = add_snow_track_custom(m_sw, -300, 560)
sw_vnorm = mel.create_material_expression(m_sw, unreal.MaterialExpressionVertexNormalWS, -600, -100)
sw_d = make_tex_obj_param(m_sw, "SlabDiffTex", t_slab_d, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, -900, -320)
sw_n = make_tex_obj_param(m_sw, "SlabNormTex", t_slab_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -900, -160)
sw_r = make_tex_obj_param(m_sw, "SlabRoughTex", t_slab_r, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 0)
sw_sn = make_tex_obj_param(m_sw, "SnowNormTex", t_snow_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -900, 160)
sw_sr = make_tex_obj_param(m_sw, "SnowRoughTex", t_snow_r, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -900, 320)

sw_tile = make_scalar(m_sw, "SlabTileCm", 200.0, -600, -320)
sw_snow_amt = make_scalar(m_sw, "SnowAmount", 0.86, -600, -240)
sw_track_str = make_scalar(m_sw, "SnowTrackStrength", 1.0, -600, -160)
sw_snow_col = make_vector(m_sw, "SnowColor", (0.85, 0.89, 0.95, 1.0), -600, 80)

sw_col_hlsl = """
float2 uv = WPos.xy / max(TileCm, 20.0);
float3 slabCol = Texture2DSample(SlabDiff, SlabDiffSampler, uv).rgb * 0.84;
float slabR = Texture2DSample(SlabRough, SlabRoughSampler, uv).r;

// Organic 2-scale rotated texture noise for natural snow cover (ZERO stripes!)
float2 ruv1 = WPos.xy / 520.0;
float2 ruv2 = float2(WPos.x * 0.72 - WPos.y * 0.69, WPos.x * 0.69 + WPos.y * 0.72) / 1450.0;
float sn1 = Texture2DSample(SnowRough, SnowRoughSampler, ruv1).r;
float sn2 = Texture2DSample(SnowRough, SnowRoughSampler, ruv2).r;
float organicN = saturate((sn1 * 0.50 + sn2 * 0.50 - 0.58) * 3.8 + 0.58);

float snowMask = saturate((organicN - (1.0 - SnowAmt) * 0.95) * 3.0) * saturate(VNorm.z * 2.0);
float trackD = saturate(TrackOut.a * TrackStr);
float effectiveSnow = saturate(snowMask * (1.0 - trackD * 0.42));

float dampEdge = saturate((0.65 - effectiveSnow) * 2.0);
slabCol *= lerp(1.0, 0.72, dampEdge);
slabR = lerp(slabR, 0.36, dampEdge * 0.7);

float3 snowC = SnowCol.rgb * lerp(0.95, 1.04, sn2);
snowC = lerp(snowC, snowC * float3(0.75, 0.81, 0.90), trackD * 0.65);

float3 outCol = lerp(slabCol, snowC, effectiveSnow);
float outRough = lerp(slabR, sn1, effectiveSnow);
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

float2 ruv1 = WPos.xy / 520.0;
float2 ruv2 = float2(WPos.x * 0.72 - WPos.y * 0.69, WPos.x * 0.69 + WPos.y * 0.72) / 1450.0;
float sn1 = Texture2DSample(SnowRough, SnowRoughSampler, ruv1).r;
float sn2 = Texture2DSample(SnowRough, SnowRoughSampler, ruv2).r;
float organicN = saturate((sn1 * 0.50 + sn2 * 0.50 - 0.58) * 3.8 + 0.58);
float snowMask = saturate((organicN - (1.0 - SnowAmt) * 0.95) * 3.0) * saturate(n.z * 2.0);

float3 sn = Texture2DSample(SnowNorm, SnowNormSampler, ruv1).xyz;
float3 snowNWS = normalize(float3(sn.x * 0.95 + n.x, sn.y * 0.95 + n.y, max(n.z, 0.2)));

float3 outN = normalize(lerp(slabNWS, snowNWS, snowMask));
float trackD = saturate(TrackOut.a * TrackStr);
outN = normalize(lerp(outN, TrackOut.rgb, trackD * snowMask * 0.9));
return outN;
"""

sw_norm_node = make_custom(
    m_sw, "SidewalkNormalWS", unreal.CustomMaterialOutputType.CMOT_FLOAT3, sw_norm_hlsl,
    ["WPos", "VNorm", "SlabNorm", "SnowNorm", "SnowRough", "TileCm", "SnowAmt", "TrackOut", "TrackStr"],
    100, 220
)
for inp, src in [
    ("WPos", sw_wpos), ("VNorm", sw_vnorm), ("SlabNorm", sw_n), ("SnowNorm", sw_sn), ("SnowRough", sw_sr),
    ("TileCm", sw_tile), ("SnowAmt", sw_snow_amt), ("TrackOut", sw_track), ("TrackStr", sw_track_str)
]:
    mel.connect_material_expressions(src, "", sw_norm_node, inp)

sw_rgb = mel.create_material_expression(m_sw, unreal.MaterialExpressionComponentMask, 340, -140)
sw_rgb.set_editor_property("r", True); sw_rgb.set_editor_property("g", True); sw_rgb.set_editor_property("b", True); sw_rgb.set_editor_property("a", False)
mel.connect_material_expressions(sw_col_node, "", sw_rgb, "")
sw_a = mel.create_material_expression(m_sw, unreal.MaterialExpressionComponentMask, 340, -20)
sw_a.set_editor_property("r", False); sw_a.set_editor_property("g", False); sw_a.set_editor_property("b", False); sw_a.set_editor_property("a", True)
mel.connect_material_expressions(sw_col_node, "", sw_a, "")

mel.connect_material_property(sw_rgb, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(sw_a, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(sw_norm_node, "", unreal.MaterialProperty.MP_NORMAL)
mel.recompile_material(m_sw)
eal.save_loaded_asset(m_sw, False)

mi_sw = unreal.load_asset(f"{DEST_MAT_PATH}/MI_Buergersteig_Winter")
mel.set_material_instance_scalar_parameter_value(mi_sw, "SlabTileCm", 200.0)
mel.set_material_instance_scalar_parameter_value(mi_sw, "SnowAmount", 0.86)
eal.save_loaded_asset(mi_sw, False)

les.save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_pkgs = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"REFINED in {time.time()-t0:.1f}s | dirty_content={len(dirty_pkgs)}, dirty_maps={len(dirty_maps)}")

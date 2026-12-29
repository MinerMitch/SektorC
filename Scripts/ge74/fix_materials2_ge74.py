
import unreal, os, time

t0 = time.time()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = ues.get_editor_world()

DEST_MAT = "/Game/SektorC/Materials/Winter_v2"
DEST_TEX = "/Game/SektorC/Textures/Winter_v2"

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

mpc_daynight = unreal.load_asset("/Game/SektorC/Materials/MPC_DayNight")
mpc_tracks   = unreal.load_asset("/Game/SektorC/Materials/MPC_SnowTracks")
rt_tracks    = unreal.load_asset("/Game/SektorC/Materials/RT_SnowTracks")

t_snow_n     = unreal.load_asset(f"{DEST_TEX}/T_Schnee_Dick_N")
t_snow_r     = unreal.load_asset(f"{DEST_TEX}/T_Schnee_Dick_R")
t_gran_d     = unreal.load_asset(f"{DEST_TEX}/T_Bordstein_Granit_D")
t_gran_n     = unreal.load_asset(f"{DEST_TEX}/T_Bordstein_Granit_N")
t_gran_r     = unreal.load_asset(f"{DEST_TEX}/T_Bordstein_Granit_R")
t_gran_ao    = unreal.load_asset(f"{DEST_TEX}/T_Bordstein_Granit_AO")

# ==============================================================================
# 2. FIX M_Bordstein_Granit_Winter (with exact TrackOrigin MPC)
# ==============================================================================
m_curb = unreal.load_asset(f"{DEST_MAT}/M_Bordstein_Granit_Winter")
mel.delete_all_material_expressions(m_curb)
m_curb.set_editor_property("tangent_space_normal", False)
m_curb.set_editor_property("two_sided", False)

track_code = r"""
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
rt_tr_obj = make_tex_obj(m_curb, rt_tracks, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR, -600, 480)
wpos_c    = mel.create_material_expression(m_curb, unreal.MaterialExpressionWorldPosition, -600, 600)
mpc_tr    = mel.create_material_expression(m_curb, unreal.MaterialExpressionCollectionParameter, -600, 720)
mpc_tr.set_editor_property("collection", mpc_tracks)
mpc_tr.set_editor_property("parameter_name", "TrackOrigin")
cam_tr    = mel.create_material_expression(m_curb, unreal.MaterialExpressionCameraVectorWS, -600, 840)
track_c   = make_custom(m_curb, "SnowTrackRelief", unreal.CustomMaterialOutputType.CMOT_FLOAT4, track_code,
                        ["TrackTex", "WorldPos", "TrackOrigin", "CamVecWS"], -300, 600)
mel.connect_material_expressions(rt_tr_obj, "", track_c, "TrackTex")
mel.connect_material_expressions(wpos_c, "", track_c, "WorldPos")
mel.connect_material_expressions(mpc_tr, "", track_c, "TrackOrigin")
mel.connect_material_expressions(cam_tr, "", track_c, "CamVecWS")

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

curb_col_hlsl = r"""
float3 n = normalize(VNorm);
float3 w = pow(abs(n), 5.0);
w /= max(w.x + w.y + w.z, 0.0001);

float sx = (n.x >= 0.0) ? 1.0 : -1.0;
float sy = (n.y >= 0.0) ? 1.0 : -1.0;
float sz = (n.z >= 0.0) ? 1.0 : -1.0;

float invT = 1.0 / max(TileCm, 20.0);
float2 uvX = float2(-sx * WPos.y, -WPos.z) * invT;
float2 uvY = float2( sy * WPos.x, -WPos.z) * invT;
float2 uvZ = float2( WPos.x,  sz * WPos.y) * invT;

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

float2 ruv1 = WPos.xy / 380.0;
float2 ruv2 = float2(WPos.x * 0.72 - WPos.y * 0.69, WPos.x * 0.69 + WPos.y * 0.72) / 1150.0;
float sn1 = Texture2DSample(SnowRough, SnowRoughSampler, ruv1).r;
float sn2 = Texture2DSample(SnowRough, SnowRoughSampler, ruv2).r;
float organicN = saturate((sn1 * 0.55 + sn2 * 0.45 - 0.52) * 3.2 + 0.5);

float isSide = 1.0 - saturate(n.z * 2.2);
float slushVar = saturate(0.45 + 0.55 * organicN) * isSide * WetSlush;
float3 wetCol = diff * lerp(1.0, 0.48, slushVar);
wetCol = lerp(wetCol, float3(0.14, 0.13, 0.12), slushVar * 0.25);
float wetRough = lerp(rough, 0.30, slushVar * 0.85);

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

curb_norm_hlsl = r"""
float3 n = normalize(VNorm);
float3 w = pow(abs(n), 5.0);
w /= max(w.x + w.y + w.z, 0.0001);

float sx = (n.x >= 0.0) ? 1.0 : -1.0;
float sy = (n.y >= 0.0) ? 1.0 : -1.0;
float sz = (n.z >= 0.0) ? 1.0 : -1.0;

float invT = 1.0 / max(TileCm, 20.0);
float2 uvX = float2(-sx * WPos.y, -WPos.z) * invT;
float2 uvY = float2( sy * WPos.x, -WPos.z) * invT;
float2 uvZ = float2( WPos.x,  sz * WPos.y) * invT;

float3 tnX = UnpackNormalMap(Texture2DSample(GranitNorm, GranitNormSampler, uvX));
float3 tnY = UnpackNormalMap(Texture2DSample(GranitNorm, GranitNormSampler, uvY));
float3 tnZ = UnpackNormalMap(Texture2DSample(GranitNorm, GranitNormSampler, uvZ));

float3 nX = n * tnX.z + float3(0.0, -sx, 0.0) * tnX.x + float3(0.0, 0.0, -1.0) * tnX.y;
float3 nY = n * tnY.z + float3(sy, 0.0, 0.0)  * tnY.x + float3(0.0, 0.0, -1.0) * tnY.y;
float3 nZ = n * tnZ.z + float3(1.0, 0.0, 0.0) * tnZ.x + float3(0.0, sz, 0.0)  * tnZ.y;
float3 granN = normalize(nX * w.x + nY * w.y + nZ * w.z);

float2 ruv1 = WPos.xy / 380.0;
float2 ruv2 = float2(WPos.x * 0.72 - WPos.y * 0.69, WPos.x * 0.69 + WPos.y * 0.72) / 1150.0;
float sn1 = Texture2DSample(SnowRough, SnowRoughSampler, ruv1).r;
float sn2 = Texture2DSample(SnowRough, SnowRoughSampler, ruv2).r;
float organicN = saturate((sn1 * 0.55 + sn2 * 0.45 - 0.52) * 3.2 + 0.5);
float topFactor = saturate((n.z - SnowThr) * 8.0);
float snowMask = saturate((organicN - (1.0 - SnowAmt) * 0.82) * 3.2) * topFactor;

float3 sn = UnpackNormalMap(Texture2DSample(SnowNorm, SnowNormSampler, ruv1));
float3 snowNWS = normalize(n * sn.z + float3(1.0, 0.0, 0.0) * (sn.x * 0.85) + float3(0.0, 1.0, 0.0) * (sn.y * 0.85));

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

c_rgb = make_mask(m_curb, True, True, True, False, 340, -140)
c_rgh = make_mask(m_curb, False, False, False, True, 340, -20)
mel.connect_material_expressions(curb_col_node, "", c_rgb, "")
mel.connect_material_expressions(curb_col_node, "", c_rgh, "")

mel.connect_material_property(c_rgb, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(c_rgh, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(curb_norm_node, "", unreal.MaterialProperty.MP_NORMAL)
mel.recompile_material(m_curb)
st_c = mel.get_statistics(m_curb)
print(f"[2] M_Bordstein_Granit_Winter OK: vs={st_c.num_vertex_shader_instructions}, ps={st_c.num_pixel_shader_instructions}, samplers={st_c.num_samplers}")

# ==============================================================================
# 3. FIX M_Fenster_InteriorParallax
# ==============================================================================
m_win = unreal.load_asset(f"{DEST_MAT}/M_Fenster_InteriorParallax")
mel.delete_all_material_expressions(m_win)
m_win.set_editor_property("two_sided", True)
m_win.set_editor_property("tangent_space_normal", True)

wpos_w   = mel.create_material_expression(m_win, unreal.MaterialExpressionWorldPosition, -900, -220)
cam_w    = mel.create_material_expression(m_win, unreal.MaterialExpressionCameraVectorWS, -900, -100)
nrm_w    = mel.create_material_expression(m_win, unreal.MaterialExpressionVertexNormalWS, -900, 20)
tsign_w  = mel.create_material_expression(m_win, unreal.MaterialExpressionTwoSidedSign, -900, 120)
mpc_dn_n = mel.create_material_expression(m_win, unreal.MaterialExpressionCollectionParameter, -900, 220)
mpc_dn_n.set_editor_property("collection", mpc_daynight)
mpc_dn_n.set_editor_property("parameter_name", "NightFactor")

p_rw     = make_scalar(m_win, "RoomWidth", 280.0, -900, 320)
p_rh     = make_scalar(m_win, "RoomHeight", 310.0, -900, 400)
p_rd     = make_scalar(m_win, "RoomDepth", 260.0, -900, 480)
p_lit    = make_scalar(m_win, "LitChance", 0.42, -900, 560)
p_emstr  = make_scalar(m_win, "EmissiveStrength", 4.5, -900, 640)
p_dayem  = make_scalar(m_win, "DayEmissiveScale", 0.04, -900, 720)
p_rough  = make_scalar(m_win, "GlassRoughness", 0.09, -900, 800)
p_frost  = make_scalar(m_win, "FrostStrength", 0.28, -900, 880)

win_emissive_code = r"""
float3 N = normalize(NrmWS) * TwoSidedSign;
float3 upVec = (abs(N.z) > 0.92) ? float3(1.0, 0.0, 0.0) : float3(0.0, 0.0, 1.0);
float3 T = normalize(cross(N, upVec));
float3 B = normalize(cross(T, N));

float uCoord = dot(WorldPos, T) / max(RoomWidth, 50.0);
float vCoord = dot(WorldPos, B) / max(RoomHeight, 50.0);
float wallBand = floor(dot(WorldPos, N) / 280.0);

float2 cellID = floor(float2(uCoord, vCoord));
float2 uv = frac(float2(uCoord, vCoord));

float h1 = frac(sin(dot(float3(cellID, wallBand), float3(127.1, 311.7, 74.7))) * 43758.5453);
float h2 = frac(sin(dot(float3(cellID, wallBand), float3(269.5, 183.3, 246.1))) * 43758.5453);
float h3 = frac(sin(dot(float3(cellID, wallBand), float3(113.5, 271.9, 124.6))) * 43758.5453);
float h4 = frac(sin(dot(float3(cellID, wallBand), float3(419.2, 97.3, 353.8))) * 43758.5453);

float3 V = -normalize(CamVecWS);
float vx = dot(V, T) / max(RoomWidth, 50.0);
float vy = dot(V, B) / max(RoomHeight, 50.0);
float vz = max(dot(V, -N), 0.08) / max(RoomDepth, 50.0);

float tx = (vx > 0.0001) ? (1.0 - uv.x) / vx : ((vx < -0.0001) ? (-uv.x / vx) : 1e5);
float ty = (vy > 0.0001) ? (1.0 - uv.y) / vy : ((vy < -0.0001) ? (-uv.y / vy) : 1e5);
float tz = 1.0 / vz;
float tHit = min(tz, min(tx, ty));
float3 hitP = saturate(float3(uv.x + vx * tHit, uv.y + vy * tHit, vz * tHit));

float isCeil  = step(0.985, hitP.y);
float isFloor = step(hitP.y, 0.015);
float isBack  = step(0.985, hitP.z) * (1.0 - isCeil) * (1.0 - isFloor);
float isSide  = saturate(1.0 - isCeil - isFloor - isBack);

float3 wallTint = lerp(float3(0.76, 0.68, 0.56), float3(0.64, 0.70, 0.72), h2);
float3 ceilCol  = float3(0.92, 0.90, 0.86);
float3 floorCol = lerp(float3(0.32, 0.22, 0.14), float3(0.42, 0.30, 0.20), h3);
float3 roomCol  = ceilCol * isCeil + floorCol * isFloor + wallTint * (isBack + isSide * 0.82);

float2 lampDelta = hitP.xz - float2(0.5, 0.48);
float lampGlow = exp(-dot(lampDelta, lampDelta) * 14.0) * isCeil * 1.65;
float vertGrad = lerp(0.52, 1.15, hitP.y);
float cornerAO = smoothstep(0.0, 0.18, min(min(hitP.x, 1.0 - hitP.x), min(hitP.y, 1.0 - hitP.y)));
float backDetail = 1.0 - isBack * step(hitP.y, 0.32) * step(0.18 + h3 * 0.2, hitP.x) * step(hitP.x, 0.55 + h3 * 0.25) * 0.42;
float artMask = isBack * step(0.48, hitP.y) * step(hitP.y, 0.74) * step(0.32, hitP.x) * step(hitP.x, 0.68);
roomCol = lerp(roomCol, roomCol * 0.55, artMask * step(0.4, h4));

float2 uvCurt = uv + float2(vx, vy) * (0.06 / max(vz, 0.001));
float hasCurtain = step(0.35, h3);
float curtEdge = 0.15 + 0.08 * h4;
float inCurt = hasCurtain * saturate(step(uvCurt.x, curtEdge) + step(1.0 - curtEdge, uvCurt.x));
float pleat = 0.78 + 0.22 * sin(uvCurt.x * 95.0);
float hasBlinds = (1.0 - hasCurtain) * step(0.55, h4);
float inBlinds = hasBlinds * step(0.68, uvCurt.y) * (0.75 + 0.25 * sin(uvCurt.y * 120.0));
float curtainAlpha = saturate(inCurt * 0.72 + inBlinds * 0.65);

float3 warmA = float3(1.00, 0.58, 0.22);
float3 warmB = float3(1.00, 0.80, 0.50);
float3 warmC = float3(0.95, 0.90, 0.78);
float3 tvCol = float3(0.48, 0.68, 1.00);
float3 lightCol = (h2 < 0.06) ? tvCol : lerp(warmA, lerp(warmB, warmC, h3), h2);

float isLit = step(1.0 - LitChance, h1);
float brightVar = lerp(0.55, 1.25, h4);
float nightVis = lerp(DayEmissiveScale, 1.0, smoothstep(0.10, 0.72, NightFactor));

float NdotV = saturate(dot(N, normalize(CamVecWS)));
float glassTrans = lerp(0.28, 1.0, pow(NdotV, 0.65));

float3 litInterior = roomCol * lightCol * (vertGrad * (0.55 + 0.45 * cornerAO) * backDetail + lampGlow);
litInterior = lerp(litInterior, lightCol * float3(0.88, 0.76, 0.62) * pleat * 0.72, curtainAlpha);

float3 unlitInterior = roomCol * float3(0.18, 0.22, 0.28) * 0.06 * (1.0 - curtainAlpha * 0.5);
float3 finalEmissive = (litInterior * isLit * brightVar * EmissiveStrength * nightVis + unlitInterior * (1.0 - isLit)) * glassTrans;
return finalEmissive;
"""

win_surface_code = r"""
float3 N = normalize(NrmWS) * TwoSidedSign;
float3 upVec = (abs(N.z) > 0.92) ? float3(1.0, 0.0, 0.0) : float3(0.0, 0.0, 1.0);
float3 T = normalize(cross(N, upVec));
float3 B = normalize(cross(T, N));

float2 fp = float2(dot(WorldPos, T), dot(WorldPos, B)) * 0.025;
float2 fl = floor(fp);
float2 fr = frac(fp);
fr = fr * fr * (3.0 - 2.0 * fr);
float a = frac(sin(dot(fl + float2(0.0, 0.0), float2(127.1, 311.7))) * 43758.5453);
float b = frac(sin(dot(fl + float2(1.0, 0.0), float2(127.1, 311.7))) * 43758.5453);
float c = frac(sin(dot(fl + float2(0.0, 1.0), float2(127.1, 311.7))) * 43758.5453);
float d = frac(sin(dot(fl + float2(1.0, 1.0), float2(127.1, 311.7))) * 43758.5453);
float smoothNoise = lerp(lerp(a, b, fr.x), lerp(c, d, fr.x), fr.y);

float frostMask = smoothstep(0.55, 0.95, smoothNoise) * FrostStrength * 0.65;
float3 glassBase = lerp(float3(0.035, 0.055, 0.085), float3(0.65, 0.72, 0.80), frostMask * 0.50);
float roughOut = saturate(lerp(GlassRoughness, 0.34, frostMask));
return float4(glassBase, roughOut);
"""

c_win_em = make_custom(
    m_win, "InteriorParallax_Emissive", unreal.CustomMaterialOutputType.CMOT_FLOAT3, win_emissive_code,
    ["WorldPos", "CamVecWS", "NrmWS", "TwoSidedSign", "NightFactor", "RoomWidth", "RoomHeight", "RoomDepth", "LitChance", "EmissiveStrength", "DayEmissiveScale"],
    -200, 0
)
for inp, node in [
    ("WorldPos", wpos_w), ("CamVecWS", cam_w), ("NrmWS", nrm_w), ("TwoSidedSign", tsign_w),
    ("NightFactor", mpc_dn_n), ("RoomWidth", p_rw), ("RoomHeight", p_rh), ("RoomDepth", p_rd),
    ("LitChance", p_lit), ("EmissiveStrength", p_emstr), ("DayEmissiveScale", p_dayem),
]:
    mel.connect_material_expressions(node, "", c_win_em, inp)

c_win_sf = make_custom(
    m_win, "GlassSurface", unreal.CustomMaterialOutputType.CMOT_FLOAT4, win_surface_code,
    ["WorldPos", "NrmWS", "TwoSidedSign", "GlassRoughness", "FrostStrength"],
    -200, 340
)
for inp, node in [
    ("WorldPos", wpos_w), ("NrmWS", nrm_w), ("TwoSidedSign", tsign_w),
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
st_w = mel.get_statistics(m_win)
print(f"[3] M_Fenster_InteriorParallax OK: vs={st_w.num_vertex_shader_instructions}, ps={st_w.num_pixel_shader_instructions}, samplers={st_w.num_samplers}")

for ap in sorted(eal.list_assets(DEST_MAT, recursive=True)):
    a = unreal.load_asset(ap)
    if isinstance(a, unreal.MaterialInstanceConstant):
        par = a.get_editor_property("parent")
        if par and par.get_name() in ("M_Gebaeude_Winter_WetBase", "M_Bordstein_Granit_Winter", "M_Fenster_InteriorParallax"):
            mel.update_material_instance(a)

print(f"ALL MATERIALS COMPILED in {time.time()-t0:.1f}s")

# ==============================================================================
# 4. CAPTURE AFTER SCREENSHOTS (Side A, Side B opposite, Curb close-up)
# ==============================================================================
out_dir = r"D:\SektorC\Screenshots\ge74"
ppv = next((a for a in eas.get_all_level_actors() if a.get_class().get_name() == "PostProcessVolume"), None)
rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
cap_actor = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
cap_comp = cap_actor.capture_component2d
cap_comp.texture_target = rt
cap_comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
cap_comp.capture_every_frame = False
cap_comp.capture_on_movement = False
cap_comp.fov_angle = 55.0
if ppv:
    s = ppv.settings
    s.override_dynamic_global_illumination_method = True
    s.dynamic_global_illumination_method = unreal.DynamicGlobalIlluminationMethod.NONE
    s.override_reflection_method = True
    s.reflection_method = unreal.ReflectionMethod.NONE
    cap_comp.post_process_settings = s
    cap_comp.post_process_blend_weight = 1.0

def snap(cam_loc, target_loc, filename):
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, target_loc)
    cap_actor.set_actor_location_and_rotation(cam_loc, rot, False, True)
    for _ in range(6):
        cap_comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, filename)
    print("CAPTURED:", filename)

# 01: Side A (exact same camera as before_close_cornerA -> facade + corner + windows + plinth)
snap(unreal.Vector(-4400.0, -14600.0, 1750.0), unreal.Vector(-5200.0, -14100.0, 1850.0), "01_fenster_und_kanten_seiteA.png")
# 02: Side B (exact same camera as before_close_cornerB -> opposite facades + corners + windows + curbs on both sides of street!)
snap(unreal.Vector(-4200.0, -17600.0, 1850.0), unreal.Vector(-3500.0, -18400.0, 1950.0), "02_fenster_und_kanten_seiteB.png")
# 03: Curb close-up (exact same camera as before_close_curb -> granite curb + snow + slush)
snap(unreal.Vector(-3900.0, -14800.0, 1720.0), unreal.Vector(-4668.0, -14389.0, 1522.0), "03_bordstein_nah.png")

cap_actor.destroy_actor()

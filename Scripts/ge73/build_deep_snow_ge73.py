
import unreal, time

t0 = time.time()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

DEST_MAT = "/Game/SektorC/Materials/Winter_v2"
DEST_TEX = "/Game/SektorC/Textures/Winter_v2"

# Load shared textures & MPC/RT
mpc_tracks = unreal.load_asset("/Game/SektorC/Materials/MPC_SnowTracks")
rt_tracks  = unreal.load_asset("/Game/SektorC/Materials/RT_SnowTracks")
t_snow_n   = unreal.load_asset(f"{DEST_TEX}/T_Schnee_Dick_N")
t_snow_r   = unreal.load_asset(f"{DEST_TEX}/T_Schnee_Dick_R")
t_roaddist = unreal.load_asset(f"{DEST_TEX}/T_RoadEdgeDist_2048")
t_asph_d   = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_asphalt_diff")
t_asph_n   = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_asphalt_nor_dx")
t_asph_r   = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_asphalt_rough")
t_cob_d    = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_stone_plinth_diff")
t_cob_n    = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_stone_plinth_nor_dx")
t_cob_r    = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_stone_plinth_rough")
t_slab_d   = unreal.load_asset(f"{DEST_TEX}/T_Buergersteig_Platten_D")
t_slab_n   = unreal.load_asset(f"{DEST_TEX}/T_Buergersteig_Platten_N")
t_slab_r   = unreal.load_asset(f"{DEST_TEX}/T_Buergersteig_Platten_R")

assert all([mpc_tracks, rt_tracks, t_snow_n, t_snow_r, t_roaddist, t_asph_d, t_slab_d]), "Missing core assets!"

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

# Upgraded 4-step POM SnowTrackRelief returning float4(nWS.x, nWS.y, rimOut, depthOut)
# Preserves BOTH deep carved track depression (R) AND pushed-up snow rim (G)!
SNOWTRACK_POM_HLSL = r"""
float worldSize = max(TrackOrigin.z, 100.0);
float snowDepth = max(TrackOrigin.w, 12.0);
float dist = length(WorldPos.xy - TrackOrigin.xy);
float fade = saturate((worldSize * 0.475 - dist) / (worldSize * 0.09));
if (fade <= 0.001) return float4(0.0, 0.0, 0.0, 0.0);

float2 baseUV = WorldPos.xy / worldSize;
float2 viewDir = CamVecWS.xy / max(CamVecWS.z, 0.30);
float maxPar = (snowDepth * 1.15) / worldSize;

// 4-step iterative Parallax Occlusion Mapping for deep carved snow walls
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

// Crisp, steep wall normals for deep 15cm snow
float reliefScale = snowDepth * 0.38;
float dHdX = (hR - hL) * reliefScale;
float dHdY = (hU - hD) * reliefScale;
float3 nWS = normalize(float3(-dHdX, -dHdY, 1.0));

float depthOut = saturate(sC.r * fade);
float rimOut   = saturate(sC.g * fade);
return float4(nWS.x, nWS.y, rimOut, depthOut);
"""

# ==============================================================================
# 1. Rebuild M_Fahrbahn_Winter_Mafia2 -> Deep Continuous Snow + Deep Crisp Tracks
# ==============================================================================
m_road = unreal.load_asset(f"{DEST_MAT}/M_Fahrbahn_Winter_Mafia2")
assert m_road is not None, "Missing M_Fahrbahn_Winter_Mafia2"
mel.delete_all_material_expressions(m_road)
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

p_r_uv    = make_scalar(m_road, "UVScale", 0.0028, -800, 260)
p_r_tint  = make_vector(m_road, "Tint", (0.58, 0.59, 0.62, 1.0), -800, 360)
p_r_cov   = make_scalar(m_road, "SnowCoverage", 0.98, -800, 500)
p_r_tstr  = make_scalar(m_road, "TrackContrast", 1.35, -800, 580)
p_r_wpo   = make_scalar(m_road, "SnowLiftCm", 4.0, -800, 660)

c_r_tr = make_custom(m_road, "SnowTrackReliefPOM", unreal.CustomMaterialOutputType.CMOT_FLOAT4, SNOWTRACK_POM_HLSL,
                     ["TrackTex", "WorldPos", "TrackOrigin", "CamVecWS"], -580, 920)
mel.connect_material_expressions(t_rd_tr, "", c_r_tr, "TrackTex")
mel.connect_material_expressions(wpos_r, "", c_r_tr, "WorldPos")
mel.connect_material_expressions(mpc_tr_r, "", c_r_tr, "TrackOrigin")
mel.connect_material_expressions(cam_r, "", c_r_tr, "CamVecWS")

road_col_code = r"""
float2 uv = WorldPos.xy * UVScale;
float3 asphCol = Texture2DSample(BaseTex, BaseTexSampler, uv).rgb * Tint.rgb;

// Multi-scale pillowy snow drift texture
float nMacro = Texture2DSample(SnowRTex, SnowRTexSampler, WorldPos.xy * 0.00055).r;
float nMed   = Texture2DSample(SnowRTex, SnowRTexSampler, WorldPos.xy * 0.0024).r;
float nFine  = Texture2DSample(SnowRTex, SnowRTexSampler, WorldPos.xy * 0.0110).r;
float drift  = nMacro * 0.48 + nMed * 0.34 + nFine * 0.18;

// Distance to nearest curb (0..600 cm) for subtle extra drift brightness along curbs
float2 mapUV = saturate((WorldPos.xy + 68040.0) / 136080.0);
float distCm = Texture2DSample(RoadDistTex, RoadDistTexSampler, mapUV).r * 600.0;
float curbDrift = 1.0 - smoothstep(15.0, 125.0, distCm);

// High, continuous fresh winter snow across the ENTIRE road
float3 snowShadowCol = float3(0.76, 0.81, 0.88);
float3 snowBrightCol = float3(0.95, 0.97, 1.00);
float3 snowCol = lerp(snowShadowCol, snowBrightCol, saturate(drift * 0.85 + 0.18 + curbDrift * 0.10));

// Subtle packed snow micro-variation in road center, NEVER bare dark asphalt
float centerPack = smoothstep(70.0, 220.0, distCm) * (1.0 - SnowCoverage);
snowCol = lerp(snowCol, snowCol * 0.90, saturate(centerPack * 1.5));

// Dynamic footprints & tire ruts from RT_SnowTracks (POM-aligned)
float rimOut   = saturate(TrackRelief.z);
float depthOut = saturate(TrackRelief.w);

// Deep cool blue-slate snow cavity shadow inside tracks + compressed slushy core in deepest ruts
float trackShadow = saturate(pow(depthOut, 0.68) * TrackContrast);
float3 deepSnowCavity = float3(0.28, 0.34, 0.44) * (0.85 + 0.30 * nFine);
float3 packedCoreCol  = lerp(deepSnowCavity, asphCol * 0.55 + float3(0.14, 0.16, 0.21), 0.38);

float3 col = snowCol;
// Pushed-up snow rim catches extra light
col = lerp(col, float3(0.98, 0.99, 1.00), rimOut * 0.65);
// Deep depressed track cavity
col = lerp(col, deepSnowCavity, saturate(trackShadow * 0.78));
col = lerp(col, packedCoreCol, smoothstep(0.60, 0.96, depthOut) * 0.58);

// Roughness: fluffy matte powder snow (0.80..0.90) vs glossy compressed snow in ruts (0.34..0.44)
float rgh = lerp(0.78, 0.90, nFine);
rgh = lerp(rgh, 0.92, rimOut * 0.5);
rgh = lerp(rgh, 0.36, saturate(depthOut * 1.15));

return float4(col, saturate(rgh));
"""

road_nrm_code = r"""
// Pillowy 2-scale deep snow normal across the whole road
float3 nS1 = Texture2DSample(SnowNTex, SnowNTexSampler, WorldPos.xy * 0.0030).xyz * 2.0 - 1.0;
float3 nS2 = Texture2DSample(SnowNTex, SnowNTexSampler, WorldPos.xy * 0.00095).xyz * 2.0 - 1.0;
float3 snowN = normalize(NrmWS + float3(nS1.x * 0.65 + nS2.x * 0.55, nS1.y * 0.65 + nS2.y * 0.55, 0.0));

// Reconstruct full world-space normal from POM SnowTrackRelief (both depression AND rim!)
float rimOut   = saturate(TrackRelief.z);
float depthOut = saturate(TrackRelief.w);
float nx = TrackRelief.x;
float ny = TrackRelief.y;
float nz = sqrt(max(0.02, 1.0 - saturate(nx * nx + ny * ny)));
float3 trN = normalize(float3(nx, ny, nz));

// Apply track normal strongly on BOTH the recessed cavity and the raised snow rim!
float trMask = saturate(max(depthOut, rimOut) * 2.0);
float3 outN = normalize(lerp(snowN, normalize(float3(trN.xy * 1.35 + snowN.xy * 0.25, trN.z)), trMask));
return outN;
"""

road_wpo_code = r"""
// Gentle pillowy snow blanket height (fades smoothly near curb so curb/snowbanks stay clean)
float2 mapUV = saturate((WorldPos.xy + 68040.0) / 136080.0);
float distCm = Texture2DSample(RoadDistTex, RoadDistTexSampler, mapUV).r * 600.0;
float curbFade = smoothstep(8.0, 60.0, distCm);
float drift = sin(WorldPos.x * 0.0035 + cos(WorldPos.y * 0.0041)) * 0.5 + 0.5;

// Sample track depth at vertex for physical snow depression in wide tire tracks
float worldSize = max(TrackOrigin.z, 100.0);
float distTr = length(WorldPos.xy - TrackOrigin.xy);
float fade = saturate((worldSize * 0.475 - distTr) / (worldSize * 0.09));
float4 tr = Texture2DSampleLevel(TrackTex, TrackTexSampler, frac(WorldPos.xy / worldSize), 0);
float dep = tr.r * fade;
float rim = tr.g * fade;

float lift = SnowLiftCm * saturate(NrmWS.z * 2.0) * (0.65 + 0.35 * drift) * (0.45 + 0.55 * curbFade);
lift = lift * (1.0 - dep * 0.95) + rim * 1.8;
return float3(0.0, 0.0, lift);
"""

c_r_col = make_custom(
    m_road, "DeepSnowRoadColorRough", unreal.CustomMaterialOutputType.CMOT_FLOAT4, road_col_code,
    ["WorldPos", "BaseTex", "SnowRTex", "RoadDistTex", "TrackRelief", "UVScale", "Tint", "SnowCoverage", "TrackContrast"],
    -200, 100
)
for inp, node in [
    ("WorldPos", wpos_r), ("BaseTex", t_rd_d), ("SnowRTex", t_rd_sr), ("RoadDistTex", t_rd_ed),
    ("TrackRelief", c_r_tr), ("UVScale", p_r_uv), ("Tint", p_r_tint), ("SnowCoverage", p_r_cov), ("TrackContrast", p_r_tstr),
]:
    mel.connect_material_expressions(node, "", c_r_col, inp)

c_r_nrm = make_custom(
    m_road, "DeepSnowRoadNormalWS", unreal.CustomMaterialOutputType.CMOT_FLOAT3, road_nrm_code,
    ["WorldPos", "NrmWS", "SnowNTex", "TrackRelief"],
    -200, 480
)
for inp, node in [
    ("WorldPos", wpos_r), ("NrmWS", nrm_r), ("SnowNTex", t_rd_sn), ("TrackRelief", c_r_tr),
]:
    mel.connect_material_expressions(node, "", c_r_nrm, inp)

c_r_wpo = make_custom(
    m_road, "DeepSnowRoadWPO", unreal.CustomMaterialOutputType.CMOT_FLOAT3, road_wpo_code,
    ["WorldPos", "NrmWS", "RoadDistTex", "TrackTex", "TrackOrigin", "SnowLiftCm"],
    -200, 740
)
for inp, node in [
    ("WorldPos", wpos_r), ("NrmWS", nrm_r), ("RoadDistTex", t_rd_ed),
    ("TrackTex", t_rd_tr), ("TrackOrigin", mpc_tr_r), ("SnowLiftCm", p_r_wpo),
]:
    mel.connect_material_expressions(node, "", c_r_wpo, inp)

r_rgb = make_mask(m_road, True, True, True, False, 120, 60)
r_rgh = make_mask(m_road, False, False, False, True, 120, 180)
mel.connect_material_expressions(c_r_col, "", r_rgb, "")
mel.connect_material_expressions(c_r_col, "", r_rgh, "")

mel.connect_material_property(r_rgb, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(r_rgh, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(c_r_nrm, "", unreal.MaterialProperty.MP_NORMAL)
mel.connect_material_property(c_r_wpo, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
mel.recompile_material(m_road)
eal.save_loaded_asset(m_road, False)
print(f"[1] Rebuilt M_Fahrbahn_Winter_Mafia2 (Deep Snow + 4-step POM Tracks) in {time.time()-t0:.1f}s")

# Update the 3 road MIs
for mi_name, cov, contrast, lift in [
    ("MI_Fahrbahn_Haupt_Mafia2", 0.96, 1.40, 4.0),
    ("MI_Fahrbahn_Neben_Mafia2", 0.99, 1.38, 4.8),
    ("MI_Fahrbahn_Kopfstein_Mafia2", 0.98, 1.38, 4.5),
]:
    mi = unreal.load_asset(f"{DEST_MAT}/{mi_name}")
    if mi:
        mel.set_material_instance_scalar_parameter_value(mi, "SnowCoverage", cov)
        mel.set_material_instance_scalar_parameter_value(mi, "TrackContrast", contrast)
        mel.set_material_instance_scalar_parameter_value(mi, "SnowLiftCm", lift)
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi, False)
        print(f"    Updated {mi_name}: SnowCoverage={cov}, TrackContrast={contrast}, SnowLiftCm={lift}")

# ==============================================================================
# 2. Rebuild M_Buergersteig_Winter -> Higher Snow + Same 4-step POM Deep Tracks
# ==============================================================================
m_sw = unreal.load_asset(f"{DEST_MAT}/M_Buergersteig_Winter")
assert m_sw is not None, "Missing M_Buergersteig_Winter"
mel.delete_all_material_expressions(m_sw)
m_sw.set_editor_property("tangent_space_normal", False)

sw_wpos   = mel.create_material_expression(m_sw, unreal.MaterialExpressionWorldPosition, -1100, -300)
sw_cam    = mel.create_material_expression(m_sw, unreal.MaterialExpressionCameraVectorWS, -1100, -180)
sw_vnorm  = mel.create_material_expression(m_sw, unreal.MaterialExpressionVertexNormalWS, -1100, -60)
sw_mpc    = mel.create_material_expression(m_sw, unreal.MaterialExpressionCollectionParameter, -1100, 60)
sw_mpc.set_editor_property("collection", mpc_tracks)
sw_mpc.set_editor_property("parameter_name", "TrackOrigin")

sw_d  = make_tex_obj(m_sw, t_slab_d, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, -1100, 200)
sw_n  = make_tex_obj(m_sw, t_slab_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -1100, 340)
sw_r  = make_tex_obj(m_sw, t_slab_r, unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE, -1100, 480)
sw_sn = make_tex_obj(m_sw, t_snow_n, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -1100, 620)
sw_sr = make_tex_obj(m_sw, t_snow_r, unreal.MaterialSamplerType.SAMPLERTYPE_GRAYSCALE, -1100, 760)
sw_tr = make_tex_obj(m_sw, rt_tracks, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR, -1100, 900)

sw_tile      = make_scalar(m_sw, "SlabTileCm", 200.0, -800, 260)
sw_snow_amt  = make_scalar(m_sw, "SnowAmount", 0.97, -800, 340)
sw_thick     = make_scalar(m_sw, "SnowThicknessCm", 5.0, -800, 420)
sw_track_str = make_scalar(m_sw, "TrackContrast", 1.38, -800, 500)

sw_track = make_custom(m_sw, "SnowTrackReliefPOM", unreal.CustomMaterialOutputType.CMOT_FLOAT4, SNOWTRACK_POM_HLSL,
                       ["TrackTex", "WorldPos", "TrackOrigin", "CamVecWS"], -580, 820)
mel.connect_material_expressions(sw_tr, "", sw_track, "TrackTex")
mel.connect_material_expressions(sw_wpos, "", sw_track, "WorldPos")
mel.connect_material_expressions(sw_mpc, "", sw_track, "TrackOrigin")
mel.connect_material_expressions(sw_cam, "", sw_track, "CamVecWS")

sw_col_hlsl = r"""
float3 n = normalize(VNorm);
float2 uvSlab = WPos.xy / max(TileCm, 20.0);
float3 slabCol = Texture2DSample(SlabDiff, SlabDiffSampler, uvSlab).rgb * 0.85;
float  slabRgh = Texture2DSample(SlabRough, SlabRoughSampler, uvSlab).r;

float nMacro = Texture2DSample(SnowRough, SnowRoughSampler, WPos.xy * 0.0007).r;
float nFine  = Texture2DSample(SnowRough, SnowRoughSampler, WPos.xy * 0.0110).r;
float drift  = nMacro * 0.62 + nFine * 0.38;

// Thick, nearly continuous deep snow on sidewalks
float snowMask = saturate((drift + SnowAmt * 1.15 - 0.55) * 3.0) * saturate(n.z * 2.0);
float3 snowCol = lerp(float3(0.79, 0.83, 0.90), float3(0.96, 0.98, 1.00), saturate(drift * 0.85 + 0.15));

float rimOut   = saturate(TrackOut.z);
float depthOut = saturate(TrackOut.w);

float3 baseCol = lerp(slabCol, snowCol, snowMask);
// Bright pushed-up rim
baseCol = lerp(baseCol, float3(0.98, 0.99, 1.00), rimOut * snowMask * 0.65);
// Deep cool blue-slate shadow inside footprints/tracks
float3 cavityCol = float3(0.30, 0.36, 0.46) * (0.85 + 0.30 * nFine);
float trShadow = saturate(pow(depthOut, 0.68) * TrackStr);
baseCol = lerp(baseCol, cavityCol, trShadow * snowMask * 0.78);
baseCol = lerp(baseCol, lerp(cavityCol, slabCol * 0.65, 0.35), smoothstep(0.65, 0.96, depthOut) * snowMask * 0.45);

float rgh = lerp(slabRgh * 0.85, lerp(0.78, 0.90, nFine), snowMask);
rgh = lerp(rgh, 0.38, saturate(depthOut * 1.1) * snowMask);
return float4(baseCol, saturate(rgh));
"""

sw_norm_hlsl = r"""
float3 n = normalize(VNorm);
float2 uvSlab = WPos.xy / max(TileCm, 20.0);
float3 sbn = Texture2DSample(SlabNorm, SlabNormSampler, uvSlab).xyz * 2.0 - 1.0;
float3 slabNWS = normalize(float3(sbn.x * 0.6 + n.x, sbn.y * 0.6 + n.y, max(n.z, 0.2)));

float3 sn1 = Texture2DSample(SnowNorm, SnowNormSampler, WPos.xy * 0.0030).xyz * 2.0 - 1.0;
float3 sn2 = Texture2DSample(SnowNorm, SnowNormSampler, WPos.xy * 0.0010).xyz * 2.0 - 1.0;
float3 snowNWS = normalize(float3(sn1.x * 0.65 + sn2.x * 0.50 + n.x, sn1.y * 0.65 + sn2.y * 0.50 + n.y, max(n.z, 0.2)));

float snowMask = saturate(SnowAmt * 1.05) * saturate(n.z * 2.0);
float3 outN = normalize(lerp(slabNWS, snowNWS, snowMask));

float rimOut   = saturate(TrackOut.z);
float depthOut = saturate(TrackOut.w);
float nx = TrackOut.x;
float ny = TrackOut.y;
float nz = sqrt(max(0.02, 1.0 - saturate(nx * nx + ny * ny)));
float3 trN = normalize(float3(nx, ny, nz));

float trMask = saturate(max(depthOut, rimOut) * 2.0) * snowMask;
outN = normalize(lerp(outN, normalize(float3(trN.xy * 1.35 + outN.xy * 0.25, trN.z)), trMask));
return outN;
"""

sw_wpo_hlsl = r"""
float n1 = sin(WPos.x * 0.0045 + cos(WPos.y * 0.0052)) * 0.5 + 0.5;
float worldSize = max(TrackOrigin.z, 100.0);
float distTr = length(WPos.xy - TrackOrigin.xy);
float fade = saturate((worldSize * 0.475 - distTr) / (worldSize * 0.09));
float4 tr = Texture2DSampleLevel(TrackTex, TrackTexSampler, frac(WPos.xy / worldSize), 0);
float dep = tr.r * fade;
float rim = tr.g * fade;
float lift = SnowThick * saturate(VNorm.z * 2.0) * SnowAmt * (0.60 + 0.40 * n1);
lift = lift * (1.0 - dep * 0.90) + rim * 1.5;
return float3(0.0, 0.0, lift);
"""

sw_col_node = make_custom(
    m_sw, "SidewalkDeepSnowColor", unreal.CustomMaterialOutputType.CMOT_FLOAT4, sw_col_hlsl,
    ["WPos", "VNorm", "SlabDiff", "SlabRough", "SnowRough", "TileCm", "SnowAmt", "TrackOut", "TrackStr"],
    -200, 60
)
for inp, src in [
    ("WPos", sw_wpos), ("VNorm", sw_vnorm), ("SlabDiff", sw_d), ("SlabRough", sw_r),
    ("SnowRough", sw_sr), ("TileCm", sw_tile), ("SnowAmt", sw_snow_amt),
    ("TrackOut", sw_track), ("TrackStr", sw_track_str),
]:
    mel.connect_material_expressions(src, "", sw_col_node, inp)

sw_norm_node = make_custom(
    m_sw, "SidewalkDeepSnowNormalWS", unreal.CustomMaterialOutputType.CMOT_FLOAT3, sw_norm_hlsl,
    ["WPos", "VNorm", "SlabNorm", "SnowNorm", "TileCm", "SnowAmt", "TrackOut"],
    -200, 380
)
for inp, src in [
    ("WPos", sw_wpos), ("VNorm", sw_vnorm), ("SlabNorm", sw_n), ("SnowNorm", sw_sn),
    ("TileCm", sw_tile), ("SnowAmt", sw_snow_amt), ("TrackOut", sw_track),
]:
    mel.connect_material_expressions(src, "", sw_norm_node, inp)

sw_wpo_node = make_custom(
    m_sw, "SidewalkDeepSnowWPO", unreal.CustomMaterialOutputType.CMOT_FLOAT3, sw_wpo_hlsl,
    ["WPos", "VNorm", "SnowAmt", "SnowThick", "TrackTex", "TrackOrigin"],
    -200, 660
)
for inp, src in [
    ("WPos", sw_wpos), ("VNorm", sw_vnorm), ("SnowAmt", sw_snow_amt), ("SnowThick", sw_thick),
    ("TrackTex", sw_tr), ("TrackOrigin", sw_mpc),
]:
    mel.connect_material_expressions(src, "", sw_wpo_node, inp)

sw_rgb = make_mask(m_sw, True, True, True, False, 120, 40)
sw_rgh = make_mask(m_sw, False, False, False, True, 120, 160)
mel.connect_material_expressions(sw_col_node, "", sw_rgb, "")
mel.connect_material_expressions(sw_col_node, "", sw_rgh, "")

mel.connect_material_property(sw_rgb, "", unreal.MaterialProperty.MP_BASE_COLOR)
mel.connect_material_property(sw_rgh, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.connect_material_property(sw_norm_node, "", unreal.MaterialProperty.MP_NORMAL)
mel.connect_material_property(sw_wpo_node, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
mel.recompile_material(m_sw)
eal.save_loaded_asset(m_sw, False)

mi_sw = unreal.load_asset(f"{DEST_MAT}/MI_Buergersteig_Winter")
if mi_sw:
    mel.set_material_instance_scalar_parameter_value(mi_sw, "SnowAmount", 0.97)
    mel.set_material_instance_scalar_parameter_value(mi_sw, "SnowThicknessCm", 5.0)
    mel.set_material_instance_scalar_parameter_value(mi_sw, "TrackContrast", 1.38)
    mel.update_material_instance(mi_sw)
    eal.save_loaded_asset(mi_sw, False)
print(f"[2] Rebuilt M_Buergersteig_Winter + MI in {time.time()-t0:.1f}s")

# ==============================================================================
# 3. Boost Landscape Snow & Track Strength (MI_Landscape_SektorC)
# ==============================================================================
mi_land = unreal.load_asset("/Game/SektorC/Materials/MI_Landscape_SektorC")
if mi_land:
    mel.set_material_instance_scalar_parameter_value(mi_land, "SnowAmount", 0.98)
    mel.set_material_instance_scalar_parameter_value(mi_land, "RoughnessMultiplier", 0.88)
    mel.set_material_instance_scalar_parameter_value(mi_land, "SnowTrackStrength", 1.65)
    mel.set_material_instance_scalar_parameter_value(mi_land, "SnowDriftRelief", 0.92)
    mel.update_material_instance(mi_land)
    eal.save_loaded_asset(mi_land, False)
    print(f"[3] Updated MI_Landscape_SektorC (SnowAmount=0.98, SnowTrackStrength=1.65, SnowDriftRelief=0.92)")

# ==============================================================================
# 4. Update SektorC_SnowTrackManager_0 & MPC_SnowTracks for Deep 15 cm Snow
# ==============================================================================
for a in eas.get_all_level_actors():
    if "SnowTrackManager" in a.get_name() or "SnowTrackManager" in a.get_class().get_name():
        a.modify()
        a.set_editor_property("snow_depth_cm", 15.0)
        a.set_editor_property("snowfall_fill_time_sec", 420.0)
        a.set_editor_property("tire_width_cm", 28.0)
        a.set_editor_property("player_step_length_cm", 54.0)
        print(f"[4] Updated {a.get_name()}: snow_depth_cm=15.0, snowfall_fill_time_sec=420.0, tire_width_cm=28.0, player_step_length_cm=54.0")

# Update MPC_SnowTracks default TrackOrigin.W = 15.0
vps = list(mpc_tracks.get_editor_property("vector_parameters"))
for vp in vps:
    if str(vp.get_editor_property("parameter_name")) == "TrackOrigin":
        dv = vp.get_editor_property("default_value")
        vp.set_editor_property("default_value", unreal.LinearColor(dv.r, dv.g, 4000.0, 15.0))
mpc_tracks.set_editor_property("vector_parameters", vps)
mpc_tracks.modify()
eal.save_loaded_asset(mpc_tracks, False)
print(f"[4b] Updated MPC_SnowTracks default TrackOrigin.W=15.0 in {time.time()-t0:.1f}s")
print("GE73_BUILD_DONE")


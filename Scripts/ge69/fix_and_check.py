
import unreal, json, math, time

t0 = time.time()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

DEST_MAT = "/Game/SektorC/Materials/Winter_v2"
DEST_TEX = "/Game/SektorC/Textures/Winter_v2"

# Check M_Gebaeude_Winter_WetBase stats first
m_bld = unreal.load_asset(f"{DEST_MAT}/M_Gebaeude_Winter_WetBase")
try:
    st_b = mel.get_statistics(m_bld)
    print(f"M_Gebaeude_Winter_WetBase OK: vs={st_b.num_vertex_shader_instructions}, ps={st_b.num_pixel_shader_instructions}, samplers={st_b.num_samplers}")
except Exception as e:
    print("M_Gebaeude_Winter_WetBase COMPILE ERR:", e)

# Rebuild M_Fahrbahn_Winter_Mafia2 cleanly with fixed variable names (EdgeSnowAmount, CenterSlushAmount)
m_road = unreal.load_asset(f"{DEST_MAT}/M_Fahrbahn_Winter_Mafia2")
mel.delete_all_material_expressions(m_road)
m_road.set_editor_property("tangent_space_normal", False)

mpc_tracks = unreal.load_asset("/Game/SektorC/Materials/MPC_SnowTracks")
rt_tracks  = unreal.load_asset("/Game/SektorC/Materials/RT_SnowTracks")
t_snow_n   = unreal.load_asset(f"{DEST_TEX}/T_Schnee_Dick_N")
t_snow_r   = unreal.load_asset(f"{DEST_TEX}/T_Schnee_Dick_R")
t_roaddist = unreal.load_asset(f"{DEST_TEX}/T_RoadEdgeDist_2048")
t_asph_d   = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_asphalt_diff")
t_asph_n   = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_asphalt_nor_dx")
t_asph_r   = unreal.load_asset("/Game/SektorC/Materials/Textures/PBR_Real/T_PBR_asphalt_rough")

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

float nMacro = Texture2DSample(SnowRTex, SnowRTexSampler, WorldPos.xy * 0.00055).r;
float nMed   = Texture2DSample(SnowRTex, SnowRTexSampler, WorldPos.xy * 0.0022).r;
float nFine  = Texture2DSample(SnowRTex, SnowRTexSampler, WorldPos.xy * 0.0095).r;
float noise  = nMacro * 0.50 + nMed * 0.32 + nFine * 0.18;

float2 mapUV = saturate((WorldPos.xy + 68040.0) / 136080.0);
float distCm = Texture2DSample(RoadDistTex, RoadDistTexSampler, mapUV).r * 600.0;

// 1) Curb-side slush & snow (0..145 cm from curb)
float edgeBand = (1.0 - smoothstep(45.0, 145.0, distCm + (noise - 0.5) * 65.0)) * EdgeSnowAmount;

// 2) Tire-track worn dark damp asphalt (~110..295 cm from curb)
float trackBand = smoothstep(75.0, 145.0, distCm) * (1.0 - smoothstep(260.0, 355.0, distCm));
float rutNoise = 0.65 + 0.35 * sin(distCm * 0.075 + nMacro * 4.0);
float wetLane = saturate(trackBand * rutNoise * TrackWetness * (0.65 + 0.55 * nMed));

// 3) Center-line slush ridge on wider roads (>280 cm from curb)
float centerBand = smoothstep(265.0, 345.0, distCm) * CenterSlushAmount * smoothstep(0.32, 0.72, noise);

float dynTrack = saturate(TrackRelief.w);
float snowCover = saturate(max(edgeBand, centerBand) * (1.0 - dynTrack * 0.85));
float slushRim  = saturate(smoothstep(0.08, 0.45, snowCover) * (1.0 - smoothstep(0.45, 0.85, snowCover)) + edgeBand * 0.35 * (1.0 - nFine));

float drySaltMask = saturate((1.0 - wetLane) * (1.0 - snowCover) * smoothstep(0.45, 0.78, nMacro));
float3 dampAsph = asphCol * lerp(0.84, 0.46, wetLane);
dampAsph = lerp(dampAsph, dampAsph * 1.18 + float3(0.09, 0.095, 0.10), drySaltMask * 0.42);

float3 slushCol = lerp(float3(0.24, 0.23, 0.22), float3(0.58, 0.59, 0.62), nFine);
float3 snowCol  = lerp(float3(0.78, 0.82, 0.88), float3(0.93, 0.95, 0.98), nMed);

float3 col = lerp(dampAsph, snowCol, smoothstep(0.18, 0.78, snowCover));
col = lerp(col, slushCol, slushRim * 0.65);
col = lerp(col, dampAsph * 0.85, dynTrack * 0.55);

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
float snowMask = saturate((1.0 - smoothstep(50.0, 150.0, distCm)) * EdgeSnowAmount);

float3 baseN = normalize(NrmWS + float3(nAsph.x, nAsph.y, 0.0) * 0.45);
float3 snowN = normalize(NrmWS + float3(nSnow.x, nSnow.y, 0.0) * 0.55);
float3 outN  = normalize(lerp(baseN, snowN, snowMask));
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

st_r = mel.get_statistics(m_road)
print(f"M_Fahrbahn_Winter_Mafia2 FIXED & COMPILED: vs={st_r.num_vertex_shader_instructions}, ps={st_r.num_pixel_shader_instructions}, samplers={st_r.num_samplers}")

# Find nearest snowbanks to Salzstrasse lamp 5 (-38733, 7223, 2179) so we can frame them clearly!
with open(r"D:\SektorC\Scripts\ge69\curb_candidates.json", "r") as fp:
    cands = json.load(fp)
cands_near = sorted(cands, key=lambda c: math.hypot(c["x"] - (-38733.3), c["y"] - 7223.6))
print("NEAREST 8 SNOWBANKS TO SALZSTRASSE LAMP 5:")
for c in cands_near[:8]:
    d = math.hypot(c["x"] - (-38733.3), c["y"] - 7223.6)
    print(f"  dist={d:.0f}cm pos=({c['x']},{c['y']},{c['z']}) n=({c['nx']},{c['ny']}) t=({c['tx']},{c['ty']}) var={c['variant']}")

# Also check why SkyLight intensity might be dark in SceneCapture2D
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    cls = a.get_class().get_name()
    if cls in ("DirectionalLight", "SkyLight"):
        print(f"LIGHT {a.get_actor_label()} ({cls}): int={a.light_component.intensity}, rot={a.get_actor_rotation()}")


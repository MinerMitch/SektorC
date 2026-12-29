
import unreal, time

t0 = time.time()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = ues.get_editor_world()

# ------------------------------------------------------------------
# 1. Create / Update MPC_SnowTracks
# ------------------------------------------------------------------
mpc_path = "/Game/SektorC/Materials/MPC_SnowTracks"
mpc = unreal.load_asset(mpc_path) if eal.does_asset_exist(mpc_path) else None
if not mpc:
    fac = unreal.MaterialParameterCollectionFactoryNew()
    mpc = at.create_asset("MPC_SnowTracks", "/Game/SektorC/Materials", unreal.MaterialParameterCollection, fac)
    print("Created MPC_SnowTracks")
else:
    print("Loaded existing MPC_SnowTracks")

vp = unreal.CollectionVectorParameter()
vp.set_editor_property("parameter_name", "TrackOrigin")
vp.set_editor_property("default_value", unreal.LinearColor(-16046.0, -7234.0, 4000.0, 6.0))
mpc.set_editor_property("vector_parameters", [vp])
eal.save_loaded_asset(mpc, False)

# ------------------------------------------------------------------
# 2. Create / Update RT_SnowTracks (1024x1024 RGBA8, TA_Wrap, Bilinear)
# ------------------------------------------------------------------
rt_path = "/Game/SektorC/Materials/RT_SnowTracks"
rt = unreal.load_asset(rt_path) if eal.does_asset_exist(rt_path) else None
if not rt:
    rt_fac = unreal.TextureRenderTargetFactoryNew()
    rt = at.create_asset("RT_SnowTracks", "/Game/SektorC/Materials", unreal.TextureRenderTarget2D, rt_fac)
    print("Created RT_SnowTracks")
else:
    print("Loaded existing RT_SnowTracks")

rt.set_editor_property("size_x", 1024)
rt.set_editor_property("size_y", 1024)
rt.set_editor_property("render_target_format", unreal.TextureRenderTargetFormat.RTF_RGBA8)
rt.set_editor_property("address_x", unreal.TextureAddress.TA_WRAP)
rt.set_editor_property("address_y", unreal.TextureAddress.TA_WRAP)
rt.set_editor_property("auto_generate_mips", False)
rt.set_editor_property("filter", unreal.TextureFilter.TF_BILINEAR)
rt.set_editor_property("clear_color", unreal.LinearColor(0.0, 0.0, 0.0, 1.0))
unreal.RenderingLibrary.clear_render_target2d(world, rt, unreal.LinearColor(0.0, 0.0, 0.0, 1.0))
eal.save_loaded_asset(rt, False)
print(f"RT_SnowTracks ready: {rt.size_x}x{rt.size_y}, fmt={rt.render_target_format}")

# ------------------------------------------------------------------
# 3. Helper: Add Snow Track Relief + AO + Roughness + Wet-Road Reveal
# ------------------------------------------------------------------
SNOW_TRACK_HLSL = """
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

float reliefScale = snowDepth * 1.10;
float dHdX = (hR - hL) * reliefScale;
float dHdY = (hU - hD) * reliefScale;
float3 nWS = normalize(float3(-dHdX, -dHdY, 1.0));
float depthOut = saturate(sC.r * fade);
return float4(nWS, depthOut);
""".strip()

def add_snow_tracks_to_material(mat_path, is_landscape=False):
    mat = unreal.load_asset(mat_path)
    if not mat:
        print(f"ERROR: Missing material {mat_path}")
        return False

    existing_scalars = [str(n) for n in mel.get_scalar_parameter_names(mat)]
    if "SnowTrackStrength" in existing_scalars:
        print(f"  {mat.get_name()} already has SnowTrackStrength — skipping node creation.")
        return True

    bc_node = mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_BASE_COLOR)
    bc_out  = mel.get_material_property_input_node_output_name(mat, unreal.MaterialProperty.MP_BASE_COLOR)
    rg_node = mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_ROUGHNESS)
    rg_out  = mel.get_material_property_input_node_output_name(mat, unreal.MaterialProperty.MP_ROUGHNESS)
    nm_node = mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_NORMAL)
    nm_out  = mel.get_material_property_input_node_output_name(mat, unreal.MaterialProperty.MP_NORMAL)
    ao_node = mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    ao_out  = mel.get_material_property_input_node_output_name(mat, unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)

    X0, Y0 = 1400, 600

    # Inputs to Custom HLSL node
    tex_obj = mel.create_material_expression(mat, unreal.MaterialExpressionTextureObject, X0 - 500, Y0 - 140)
    tex_obj.set_editor_property("texture", rt)
    tex_obj.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)

    wpos = mel.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, X0 - 500, Y0)

    mpc_node = mel.create_material_expression(mat, unreal.MaterialExpressionCollectionParameter, X0 - 500, Y0 + 140)
    mpc_node.set_editor_property("collection", mpc)
    mpc_node.set_editor_property("parameter_name", "TrackOrigin")

    cam_vec = mel.create_material_expression(mat, unreal.MaterialExpressionCameraVectorWS, X0 - 500, Y0 + 280)

    custom = mel.create_material_expression(mat, unreal.MaterialExpressionCustom, X0 - 200, Y0 + 40)
    custom.set_editor_property("description", "SnowTrackRelief")
    custom.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT4)
    custom.set_editor_property("code", SNOW_TRACK_HLSL)

    inputs = []
    for nm in ["TrackTex", "WorldPos", "TrackOrigin", "CamVecWS"]:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", nm)
        inputs.append(ci)
    custom.set_editor_property("inputs", inputs)

    mel.connect_material_expressions(tex_obj, "", custom, "TrackTex")
    mel.connect_material_expressions(wpos, "", custom, "WorldPos")
    mel.connect_material_expressions(mpc_node, "", custom, "TrackOrigin")
    mel.connect_material_expressions(cam_vec, "", custom, "CamVecWS")

    # Mask RGB = nWS, A = rawTrackDepth
    mask_rgb = mel.create_material_expression(mat, unreal.MaterialExpressionComponentMask, X0 + 40, Y0 - 60)
    mask_rgb.set_editor_property("r", True)
    mask_rgb.set_editor_property("g", True)
    mask_rgb.set_editor_property("b", True)
    mask_rgb.set_editor_property("a", False)
    mel.connect_material_expressions(custom, "", mask_rgb, "")

    mask_a = mel.create_material_expression(mat, unreal.MaterialExpressionComponentMask, X0 + 40, Y0 + 120)
    mask_a.set_editor_property("r", False)
    mask_a.set_editor_property("g", False)
    mask_a.set_editor_property("b", False)
    mask_a.set_editor_property("a", True)
    mel.connect_material_expressions(custom, "", mask_a, "")

    # Up-vector mask so vertical curbs don't get tracks
    vnorm = mel.create_material_expression(mat, unreal.MaterialExpressionVertexNormalWS, X0 - 180, Y0 + 340)
    up_b = mel.create_material_expression(mat, unreal.MaterialExpressionComponentMask, X0 - 20, Y0 + 340)
    up_b.set_editor_property("r", False)
    up_b.set_editor_property("g", False)
    up_b.set_editor_property("b", True)
    up_b.set_editor_property("a", False)
    mel.connect_material_expressions(vnorm, "", up_b, "")

    c_up_sub = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, X0 - 20, Y0 + 440)
    c_up_sub.set_editor_property("r", 0.55)
    up_sub = mel.create_material_expression(mat, unreal.MaterialExpressionSubtract, X0 + 120, Y0 + 360)
    mel.connect_material_expressions(up_b, "", up_sub, "A")
    mel.connect_material_expressions(c_up_sub, "", up_sub, "B")

    c_up_mul = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, X0 + 120, Y0 + 460)
    c_up_mul.set_editor_property("r", 4.0)
    up_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, X0 + 260, Y0 + 360)
    mel.connect_material_expressions(up_sub, "", up_mul, "A")
    mel.connect_material_expressions(c_up_mul, "", up_mul, "B")

    up_sat = mel.create_material_expression(mat, unreal.MaterialExpressionSaturate, X0 + 380, Y0 + 360)
    mel.connect_material_expressions(up_mul, "", up_sat, "")

    # Scalar parameter SnowTrackStrength (also acts as idempotency marker)
    p_str = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, X0 + 40, Y0 + 220)
    p_str.set_editor_property("parameter_name", "SnowTrackStrength")
    p_str.set_editor_property("default_value", 1.0)

    depth_mul1 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, X0 + 220, Y0 + 140)
    mel.connect_material_expressions(mask_a, "", depth_mul1, "A")
    mel.connect_material_expressions(p_str, "", depth_mul1, "B")

    track_depth = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, X0 + 380, Y0 + 160)
    mel.connect_material_expressions(depth_mul1, "", track_depth, "A")
    mel.connect_material_expressions(up_sat, "", track_depth, "B")

    # Transform nWS (World -> Tangent)
    n_xform = mel.create_material_expression(mat, unreal.MaterialExpressionTransform, X0 + 220, Y0 - 80)
    n_xform.set_editor_property("transform_source_type", unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD)
    n_xform.set_editor_property("transform_type", unreal.MaterialVectorCoordTransform.TRANSFORM_TANGENT)
    mel.connect_material_expressions(mask_rgb, "", n_xform, "")

    # --- BASE COLOR: Cool blue-grey shadow AO in tracks + subtle wet dark asphalt reveal in deep tire ruts ---
    if bc_node:
        c_white = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, X0 + 460, Y0 - 300)
        c_white.set_editor_property("constant", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))

        c_shadow = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, X0 + 460, Y0 - 180)
        c_shadow.set_editor_property("constant", unreal.LinearColor(0.46, 0.54, 0.67, 1.0))

        lerp_tint = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, X0 + 660, Y0 - 240)
        mel.connect_material_expressions(c_white, "", lerp_tint, "A")
        mel.connect_material_expressions(c_shadow, "", lerp_tint, "B")
        mel.connect_material_expressions(track_depth, "", lerp_tint, "Alpha")

        bc_shaded = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, X0 + 840, Y0 - 240)
        mel.connect_material_expressions(bc_node, bc_out, bc_shaded, "A")
        mel.connect_material_expressions(lerp_tint, "", bc_shaded, "B")

        if not is_landscape:
            # Deep tire rut -> subtle dark wet asphalt/cobble reveal at bottom of rut
            c_sub = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, X0 + 540, Y0 - 40)
            c_sub.set_editor_property("r", 0.62)
            deep_sub = mel.create_material_expression(mat, unreal.MaterialExpressionSubtract, X0 + 680, Y0 - 40)
            mel.connect_material_expressions(track_depth, "", deep_sub, "A")
            mel.connect_material_expressions(c_sub, "", deep_sub, "B")

            c_gain = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, X0 + 680, Y0 + 40)
            c_gain.set_editor_property("r", 0.95)
            deep_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, X0 + 820, Y0 - 20)
            mel.connect_material_expressions(deep_sub, "", deep_mul, "A")
            mel.connect_material_expressions(c_gain, "", deep_mul, "B")

            deep_sat = mel.create_material_expression(mat, unreal.MaterialExpressionSaturate, X0 + 960, Y0 - 20)
            mel.connect_material_expressions(deep_mul, "", deep_sat, "")

            c_asphalt = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, X0 + 840, Y0 - 120)
            c_asphalt.set_editor_property("constant", unreal.LinearColor(0.06, 0.07, 0.09, 1.0))

            bc_final = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, X0 + 1120, Y0 - 200)
            mel.connect_material_expressions(bc_shaded, "", bc_final, "A")
            mel.connect_material_expressions(c_asphalt, "", bc_final, "B")
            mel.connect_material_expressions(deep_sat, "", bc_final, "Alpha")
            mel.connect_material_property(bc_final, "", unreal.MaterialProperty.MP_BASE_COLOR)
        else:
            mel.connect_material_property(bc_shaded, "", unreal.MaterialProperty.MP_BASE_COLOR)

    # --- ROUGHNESS: Compacted wet snow inside tracks has crisp specular sheen (0.34) ---
    if rg_node:
        c_wet_rg = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, X0 + 660, Y0 + 140)
        c_wet_rg.set_editor_property("r", 0.34)
        rg_lerp = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, X0 + 860, Y0 + 120)
        mel.connect_material_expressions(rg_node, rg_out, rg_lerp, "A")
        mel.connect_material_expressions(c_wet_rg, "", rg_lerp, "B")
        mel.connect_material_expressions(track_depth, "", rg_lerp, "Alpha")
        mel.connect_material_property(rg_lerp, "", unreal.MaterialProperty.MP_ROUGHNESS)

    # --- NORMAL: Blend road/terrain normal with crisp 4-tap track normal relief ---
    if nm_node:
        # On flat snow-covered roads, soften underlying asphalt normal (0.72) and apply full track relief
        c_soft = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, X0 + 460, Y0 + 260)
        c_soft.set_editor_property("r", 0.72)
        up_soft = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, X0 + 600, Y0 + 260)
        mel.connect_material_expressions(up_sat, "", up_soft, "A")
        mel.connect_material_expressions(c_soft, "", up_soft, "B")

        # Where trackDepth > 0, push normal alpha up to 1.0 for crisp sunlit/lamplit relief
        n_alpha = mel.create_material_expression(mat, unreal.MaterialExpressionMax, X0 + 740, Y0 + 260)
        mel.connect_material_expressions(up_soft, "", n_alpha, "A")
        mel.connect_material_expressions(track_depth, "", n_alpha, "B")

        nm_lerp = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, X0 + 920, Y0 + 240)
        mel.connect_material_expressions(nm_node, nm_out, nm_lerp, "A")
        mel.connect_material_expressions(n_xform, "", nm_lerp, "B")
        mel.connect_material_expressions(n_alpha, "", nm_lerp, "Alpha")
        mel.connect_material_property(nm_lerp, "", unreal.MaterialProperty.MP_NORMAL)
    else:
        mel.connect_material_property(n_xform, "", unreal.MaterialProperty.MP_NORMAL)

    # --- AMBIENT OCCLUSION: Deepen occlusion inside boot prints & tire ruts ---
    c_ao1 = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, X0 + 540, Y0 + 420)
    c_ao1.set_editor_property("r", 1.0)
    c_ao0 = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, X0 + 540, Y0 + 500)
    c_ao0.set_editor_property("r", 0.32)
    ao_track = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, X0 + 700, Y0 + 440)
    mel.connect_material_expressions(c_ao1, "", ao_track, "A")
    mel.connect_material_expressions(c_ao0, "", ao_track, "B")
    mel.connect_material_expressions(track_depth, "", ao_track, "Alpha")

    if ao_node:
        ao_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, X0 + 900, Y0 + 440)
        mel.connect_material_expressions(ao_node, ao_out, ao_mul, "A")
        mel.connect_material_expressions(ao_track, "", ao_mul, "B")
        mel.connect_material_property(ao_mul, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    else:
        mel.connect_material_property(ao_track, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)

    mel.recompile_material(mat)
    eal.save_loaded_asset(mat, False)
    print(f"  Upgraded & compiled {mat.get_name()} (NumExpr={mel.get_num_material_expressions(mat)})")
    return True

add_snow_tracks_to_material("/Game/SektorC/Map/Strassen_v6/Materials/M_Strassen_v6_PBR", is_landscape=False)
add_snow_tracks_to_material("/Game/SektorC/Materials/M_Landscape_SektorC", is_landscape=True)

# ------------------------------------------------------------------
# 4. Update all 7 MI_Strassen_v6_* instances to fresh ~5-6 cm snow blanket
# ------------------------------------------------------------------
mi_presets = {
    "MI_Strassen_v6_Asphalt_Haupt":    {"SnowAmount": 0.90, "SnowThreshold": 0.25, "SnowContrast": 4.5, "SnowRoughness": 0.76, "SnowTrackStrength": 1.0},
    "MI_Strassen_v6_Asphalt_Neben":    {"SnowAmount": 0.94, "SnowThreshold": 0.20, "SnowContrast": 4.5, "SnowRoughness": 0.78, "SnowTrackStrength": 1.0},
    "MI_Strassen_v6_Kopfsteinpflaster":{"SnowAmount": 0.92, "SnowThreshold": 0.22, "SnowContrast": 4.5, "SnowRoughness": 0.76, "SnowTrackStrength": 1.0},
    "MI_Strassen_v6_Buergersteig":     {"SnowAmount": 0.95, "SnowThreshold": 0.20, "SnowContrast": 4.5, "SnowRoughness": 0.78, "SnowTrackStrength": 1.0},
    "MI_Strassen_v6_Parkweg":          {"SnowAmount": 0.96, "SnowThreshold": 0.15, "SnowContrast": 4.0, "SnowRoughness": 0.80, "SnowTrackStrength": 1.0},
    "MI_Strassen_v6_Gleise":           {"SnowAmount": 0.88, "SnowThreshold": 0.30, "SnowContrast": 4.5, "SnowRoughness": 0.74, "SnowTrackStrength": 0.95},
    "MI_Strassen_v6_Bordstein_Granit": {"SnowAmount": 0.88, "SnowThreshold": 0.72, "SnowContrast": 8.0, "SnowRoughness": 0.76, "SnowTrackStrength": 0.65},
}

for name, params in mi_presets.items():
    mi = unreal.load_asset(f"/Game/SektorC/Map/Strassen_v6/Materials/{name}")
    if mi:
        for k, v in params.items():
            mel.set_material_instance_scalar_parameter_value(mi, k, v)
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi, False)
        print(f"  Updated {name}: SnowAmount={params['SnowAmount']}, Threshold={params['SnowThreshold']}")

# ------------------------------------------------------------------
# 5. Spawn / Configure SektorC_SnowTrackManager in L_Schlossberg
# ------------------------------------------------------------------
existing_mgr = None
for a in eas.get_all_level_actors():
    if a.get_class().get_name() == "SektorCSnowTrackManager":
        existing_mgr = a
        break

if existing_mgr:
    mgr = existing_mgr
    print("Found existing SektorC_SnowTrackManager")
else:
    mgr = eas.spawn_actor_from_class(unreal.SektorCSnowTrackManager, unreal.Vector(-16046.0, -7234.0, 1950.0))
    mgr.set_actor_label("SektorC_SnowTrackManager")
    print("Spawned SektorC_SnowTrackManager")

mgr.set_folder_path("05_Winter_Schneefall")
mgr.set_editor_property("track_render_target", rt)
mgr.set_editor_property("snow_tracks_mpc", mpc)
mgr.set_editor_property("track_world_size_cm", 4000.0)
mgr.set_editor_property("snow_depth_cm", 6.0)
mgr.set_editor_property("player_step_length_cm", 58.0)
mgr.set_editor_property("foot_lateral_offset_cm", 13.0)
mgr.set_editor_property("tire_width_cm", 26.0)
mgr.set_editor_property("snowfall_fill_time_sec", 105.0)
mgr.set_editor_property("npc_track_radius_cm", 1800.0)

# Test-stamp and clear to verify GPU upload path cleanly
mgr.stamp_test_pattern_at(unreal.Vector(-16046.0, -7234.0, 1906.0))
print("Test-stamp GPU upload succeeded!")
mgr.clear_all_tracks()
print("ClearAllTracks succeeded!")

# Save level and all dirty packages
ls_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ls_sub.save_current_level()
eal.save_directory("/Game/SektorC/Materials", only_if_is_dirty=True, recursive=True)
eal.save_directory("/Game/SektorC/Map/Strassen_v6/Materials", only_if_is_dirty=True, recursive=True)

print(f"GE59_SETUP_DONE in {time.time()-t0:.1f}s")

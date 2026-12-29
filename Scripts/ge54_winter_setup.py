
import unreal, time

t0 = time.time()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = les.get_editor_world()

# ------------------------------------------------------------------
# 1. LANDSCAPE: Activate built-in SnowAmount on MI_Landscape_SektorC
# ------------------------------------------------------------------
mi_land = unreal.load_asset("/Game/SektorC/Materials/MI_Landscape_SektorC")
if mi_land:
    mel.set_material_instance_scalar_parameter_value(mi_land, "SnowAmount", 0.95)
    mel.update_material_instance(mi_land)
    print("1. Landscape MI_Landscape_SektorC -> SnowAmount = 0.95")

# ------------------------------------------------------------------
# 2. MASTER MATERIALS: Add World-Space Up-Vector Snow Layer
#    to M_Gebaeude_v6_PBR, M_Landmark_PBR, M_Strassen_v6_PBR
# ------------------------------------------------------------------
def add_world_snow_to_master(mat_path, default_amount=0.92, default_thresh=0.52, default_contrast=6.0, default_rough=0.72, noise_scale=0.0028, noise_amp=0.16):
    mat = unreal.load_asset(mat_path)
    if not mat:
        print(f"  WARN: Master not found: {mat_path}")
        return False
    # Check if already has SnowAmount parameter (avoid duplicating nodes on re-run!)
    existing_scalars = [str(n) for n in mel.get_scalar_parameter_names(mat)]
    if "SnowAmount" in existing_scalars:
        print(f"  Master {mat.get_name()} already has SnowAmount — updating defaults only.")
        return True

    bc_node = mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_BASE_COLOR)
    bc_out  = mel.get_material_property_input_node_output_name(mat, unreal.MaterialProperty.MP_BASE_COLOR)
    rg_node = mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_ROUGHNESS)
    rg_out  = mel.get_material_property_input_node_output_name(mat, unreal.MaterialProperty.MP_ROUGHNESS)

    if not bc_node:
        print(f"  WARN: {mat.get_name()} has no BaseColor input node!")
        return False

    X0, Y0 = 500, 500
    # VertexNormalWS -> B (Up vector Z)
    vnorm = mel.create_material_expression(mat, unreal.MaterialExpressionVertexNormalWS, X0 - 600, Y0)
    mask_b = mel.create_material_expression(mat, unreal.MaterialExpressionComponentMask, X0 - 420, Y0)
    mask_b.set_editor_property("r", False)
    mask_b.set_editor_property("g", False)
    mask_b.set_editor_property("b", True)
    mask_b.set_editor_property("a", False)
    mel.connect_material_expressions(vnorm, "", mask_b, "")

    # Organic world-space noise breakup
    wpos = mel.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, X0 - 800, Y0 + 180)
    noise = mel.create_material_expression(mat, unreal.MaterialExpressionNoise, X0 - 580, Y0 + 180)
    noise.set_editor_property("scale", noise_scale)
    noise.set_editor_property("levels", 3)
    noise.set_editor_property("output_min", -1.0)
    noise.set_editor_property("output_max", 1.0)
    mel.connect_material_expressions(wpos, "", noise, "Position")

    n_amp = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, X0 - 580, Y0 + 320)
    n_amp.set_editor_property("r", noise_amp)
    n_mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, X0 - 400, Y0 + 200)
    mel.connect_material_expressions(noise, "", n_mul, "A")
    mel.connect_material_expressions(n_amp, "", n_mul, "B")

    # N.z + noise
    nz_add = mel.create_material_expression(mat, unreal.MaterialExpressionAdd, X0 - 240, Y0 + 60)
    mel.connect_material_expressions(mask_b, "", nz_add, "A")
    mel.connect_material_expressions(n_mul, "", nz_add, "B")

    # Subtract SnowThreshold
    p_thresh = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, X0 - 240, Y0 + 220)
    p_thresh.set_editor_property("parameter_name", "SnowThreshold")
    p_thresh.set_editor_property("default_value", default_thresh)
    sub_t = mel.create_material_expression(mat, unreal.MaterialExpressionSubtract, X0 - 80, Y0 + 100)
    mel.connect_material_expressions(nz_add, "", sub_t, "A")
    mel.connect_material_expressions(p_thresh, "", sub_t, "B")

    # Multiply by SnowContrast -> Saturate
    p_cont = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, X0 - 80, Y0 + 240)
    p_cont.set_editor_property("parameter_name", "SnowContrast")
    p_cont.set_editor_property("default_value", default_contrast)
    mul_c = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, X0 + 80, Y0 + 100)
    mel.connect_material_expressions(sub_t, "", mul_c, "A")
    mel.connect_material_expressions(p_cont, "", mul_c, "B")

    sat = mel.create_material_expression(mat, unreal.MaterialExpressionSaturate, X0 + 220, Y0 + 100)
    mel.connect_material_expressions(mul_c, "", sat, "")

    # Multiply by SnowAmount
    p_amt = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, X0 + 220, Y0 + 240)
    p_amt.set_editor_property("parameter_name", "SnowAmount")
    p_amt.set_editor_property("default_value", default_amount)
    snow_mask = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, X0 + 380, Y0 + 120)
    mel.connect_material_expressions(sat, "", snow_mask, "A")
    mel.connect_material_expressions(p_amt, "", snow_mask, "B")

    # SnowColor VectorParameter
    p_col = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, X0 + 380, Y0 - 120)
    p_col.set_editor_property("parameter_name", "SnowColor")
    p_col.set_editor_property("default_value", unreal.LinearColor(0.80, 0.85, 0.92, 1.0))

    # Lerp BaseColor
    lerp_bc = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, X0 + 620, Y0 - 40)
    mel.connect_material_expressions(bc_node, bc_out, lerp_bc, "A")
    mel.connect_material_expressions(p_col, "", lerp_bc, "B")
    mel.connect_material_expressions(snow_mask, "", lerp_bc, "Alpha")
    mel.connect_material_property(lerp_bc, "", unreal.MaterialProperty.MP_BASE_COLOR)

    # Lerp Roughness (if connected)
    if rg_node:
        p_rg = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, X0 + 380, Y0 + 360)
        p_rg.set_editor_property("parameter_name", "SnowRoughness")
        p_rg.set_editor_property("default_value", default_rough)
        lerp_rg = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, X0 + 620, Y0 + 220)
        mel.connect_material_expressions(rg_node, rg_out, lerp_rg, "A")
        mel.connect_material_expressions(p_rg, "", lerp_rg, "B")
        mel.connect_material_expressions(snow_mask, "", lerp_rg, "Alpha")
        mel.connect_material_property(lerp_rg, "", unreal.MaterialProperty.MP_ROUGHNESS)

    mel.recompile_material(mat)
    print(f"  2. Added World-Space Snow to {mat.get_name()} (SnowAmount={default_amount}, Thresh={default_thresh})")
    return True

add_world_snow_to_master("/Game/SektorC/Map/Gebaeude_v6/Materials/M_Gebaeude_v6_PBR", 0.92, 0.50, 6.5, 0.72, 0.0028, 0.16)
add_world_snow_to_master("/Game/SektorC/Map/Landmarks_Schlossberg/Materials/M_Landmark_PBR", 0.92, 0.52, 6.5, 0.72, 0.0028, 0.16)
add_world_snow_to_master("/Game/SektorC/Map/Strassen_v6/Materials/M_Strassen_v6_PBR", 0.45, 0.45, 5.0, 0.74, 0.0022, 0.28)

# Fine-tune Strassen_v6 Material Instances for realistic Chemnitz winter roads & sidewalks
strassen_tuning = {
    "MI_Strassen_v6_Buergersteig":      {"SnowAmount": 0.85, "SnowThreshold": 0.25, "SnowContrast": 4.0},
    "MI_Strassen_v6_Bordstein_Granit":  {"SnowAmount": 0.65, "SnowThreshold": 0.55, "SnowContrast": 6.0},
    "MI_Strassen_v6_Parkweg":           {"SnowAmount": 0.92, "SnowThreshold": 0.15, "SnowContrast": 3.5},
    "MI_Strassen_v6_Asphalt_Haupt":     {"SnowAmount": 0.28, "SnowThreshold": 0.78, "SnowContrast": 4.5, "RoughnessMult": 0.55},
    "MI_Strassen_v6_Asphalt_Neben":     {"SnowAmount": 0.52, "SnowThreshold": 0.68, "SnowContrast": 4.5, "RoughnessMult": 0.65},
    "MI_Strassen_v6_Kopfsteinpflaster": {"SnowAmount": 0.55, "SnowThreshold": 0.65, "SnowContrast": 4.5, "RoughnessMult": 0.62},
    "MI_Strassen_v6_Gleise":            {"SnowAmount": 0.65, "SnowThreshold": 0.50, "SnowContrast": 4.5},
}
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
    smc = a.static_mesh_component
    if not smc or not smc.static_mesh: continue
    if smc.static_mesh.get_name() in ("SM_Strassen_Fahrbahn_v6", "SM_Strassen_Buergersteige_v6"):
        for i in range(smc.get_num_materials()):
            mi = smc.get_material(i)
            if mi and isinstance(mi, unreal.MaterialInstanceConstant) and mi.get_name() in strassen_tuning:
                for k, v in strassen_tuning[mi.get_name()].items():
                    mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
                mel.update_material_instance(mi)
                print(f"  Tuned {mi.get_name()}: {strassen_tuning[mi.get_name()]}")

# ------------------------------------------------------------------
# 3. VEGETATION: Swap all 8,170 Sommer trees/shrubs to Winter meshes
#    (all have simple_col=1 GE-51 trunk collisions!) & hide PCG grass
# ------------------------------------------------------------------
winter_map = {
    "SM_Baum_Birke_Sommer":        "/Game/SektorC/Foliage/Winter/SM_Baum_Birke_Winter",
    "SM_Baum_Jung_Klein_Sommer":   "/Game/SektorC/Foliage/Winter/SM_Baum_Jung_Klein_Winter",
    "SM_Baum_Laub_Gross_Sommer":   "/Game/SektorC/Foliage/Winter/SM_Baum_Laub_Gross_Winter",
    "SM_Baum_Laub_Schlank_Sommer": "/Game/SektorC/Foliage/Winter/SM_Baum_Laub_Schlank_Winter",
    "SM_Baum_Nadel_Fichte_Sommer": "/Game/SektorC/Foliage/Winter/SM_Baum_Nadel_Fichte_Winter",
    "SM_Gebuesch_Niedrig_Sommer":  "/Game/SektorC/Foliage/Winter/SM_Gebuesch_Niedrig_Winter",
}
swapped_instances = 0
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        if c.static_mesh and c.static_mesh.get_name() in winter_map:
            w_sm = unreal.load_asset(winter_map[c.static_mesh.get_name()])
            if w_sm:
                cnt = c.get_instance_count()
                c.set_static_mesh(w_sm)
                swapped_instances += cnt
                print(f"  3. Swapped {a.get_actor_label()} ({cnt}x) -> {w_sm.get_name()}")

# Hide green summer grass on SC_PCG_Schlossberg_Gras
grass_hidden = 0
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label() == "SC_PCG_Schlossberg_Gras":
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            if any(k in c.get_name() for k in ("Gras", "Wildkraut")):
                c.set_visibility(False, True)
                c.set_hidden_in_game(True, True)
                grass_hidden += c.get_instance_count()
                print(f"  3. Hid summer PCG component {c.get_name()} ({c.get_instance_count()}x)")
print(f"  VEGETATION SUMMARY: swapped_winter_trees={swapped_instances}, hidden_summer_grass={grass_hidden}")

# ------------------------------------------------------------------
# 4. WINTER LIGHTING, SKY, CLOUDS, FOG & POST-PROCESS
# ------------------------------------------------------------------
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    lbl = a.get_actor_label()
    if lbl == "SC_Sonne":
        a.set_actor_rotation(unreal.Rotator(0.0, -25.0, -135.0), False)
        lc = a.get_component_by_class(unreal.DirectionalLightComponent)
        if lc:
            lc.set_intensity(5.2)
            lc.set_use_temperature(True)
            lc.set_temperature(7000.0)
            lc.set_light_color(unreal.LinearColor(0.90, 0.94, 1.0, 1.0))
        print("  4. SC_Sonne -> Winter sun Pitch=-25, Yaw=-135, 7000K, 5.2 lux")
    elif lbl == "SC_SkyLight":
        slc = a.get_component_by_class(unreal.SkyLightComponent)
        if slc:
            slc.set_editor_property("real_time_capture", True)
            slc.set_intensity(1.15)
            slc.set_light_color(unreal.LinearColor(0.84, 0.90, 1.0, 1.0))
            slc.recapture_sky()
        print("  4. SC_SkyLight -> RealTimeCapture=True, cool winter sky, recaptured")
    elif lbl == "SC_Stadtdunst":
        fc = a.get_component_by_class(unreal.ExponentialHeightFogComponent)
        if fc:
            fc.set_fog_density(0.016)
            fc.set_fog_height_falloff(0.24)
            fc.set_start_distance(1200.0)
            fc.set_fog_inscattering_color(unreal.LinearColor(0.56, 0.65, 0.78, 1.0))
        print("  4. SC_Stadtdunst -> Cool winter haze (density=0.016, blue-grey)")
    elif lbl == "PPV_Noir_SektorC":
        st = a.get_editor_property("settings")
        st.set_editor_property("override_white_temp", True)
        st.set_editor_property("white_temp", 6850.0)
        st.set_editor_property("override_auto_exposure_bias", True)
        st.set_editor_property("auto_exposure_bias", -0.20)
        a.set_editor_property("settings", st)
        print("  4. PPV_Noir_SektorC -> Winter WhiteTemp=6850K, ExposureBias=-0.20")

print(f"WINTER_SETUP_A DONE in {time.time()-t0:.1f}s")


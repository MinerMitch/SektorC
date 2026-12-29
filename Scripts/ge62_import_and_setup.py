
import unreal, os, glob, json, time

t0 = time.time()
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
SML = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ELL = unreal.EditorLevelLibrary

# ------------------------------------------------------------------
# 1. ADD WORLD-SPACE SNOW TO FOLIAGE MASTER MATERIALS (idempotent)
# ------------------------------------------------------------------
def add_world_snow_to_master(mat_path, default_amount=0.62, default_thresh=0.56, default_contrast=6.5, default_rough=0.72, noise_scale=0.015, noise_amp=0.14):
    mat = EAL.load_asset(mat_path)
    if not mat:
        print(f"WARN: Master not found: {mat_path}")
        return False
    existing_scalars = [str(n) for n in MEL.get_scalar_parameter_names(mat)]
    if "SnowAmount" in existing_scalars:
        print(f"Master {mat.get_name()} already has SnowAmount — skipping node creation.")
        return True

    bc_node = MEL.get_material_property_input_node(mat, unreal.MaterialProperty.MP_BASE_COLOR)
    bc_out  = MEL.get_material_property_input_node_output_name(mat, unreal.MaterialProperty.MP_BASE_COLOR)
    rg_node = MEL.get_material_property_input_node(mat, unreal.MaterialProperty.MP_ROUGHNESS)
    rg_out  = MEL.get_material_property_input_node_output_name(mat, unreal.MaterialProperty.MP_ROUGHNESS)
    if not bc_node:
        print(f"WARN: {mat.get_name()} has no BaseColor input node!")
        return False

    X0, Y0 = 600, 600
    vnorm = MEL.create_material_expression(mat, unreal.MaterialExpressionVertexNormalWS, X0 - 600, Y0)
    mask_b = MEL.create_material_expression(mat, unreal.MaterialExpressionComponentMask, X0 - 420, Y0)
    mask_b.set_editor_property("r", False)
    mask_b.set_editor_property("g", False)
    mask_b.set_editor_property("b", True)
    mask_b.set_editor_property("a", False)
    MEL.connect_material_expressions(vnorm, "", mask_b, "")

    wpos = MEL.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, X0 - 800, Y0 + 180)
    noise = MEL.create_material_expression(mat, unreal.MaterialExpressionNoise, X0 - 580, Y0 + 180)
    noise.set_editor_property("scale", noise_scale)
    noise.set_editor_property("levels", 3)
    noise.set_editor_property("output_min", -1.0)
    noise.set_editor_property("output_max", 1.0)
    MEL.connect_material_expressions(wpos, "", noise, "Position")

    n_amp = MEL.create_material_expression(mat, unreal.MaterialExpressionConstant, X0 - 580, Y0 + 320)
    n_amp.set_editor_property("r", noise_amp)
    n_mul = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, X0 - 400, Y0 + 200)
    MEL.connect_material_expressions(noise, "", n_mul, "A")
    MEL.connect_material_expressions(n_amp, "", n_mul, "B")

    nz_add = MEL.create_material_expression(mat, unreal.MaterialExpressionAdd, X0 - 240, Y0 + 60)
    MEL.connect_material_expressions(mask_b, "", nz_add, "A")
    MEL.connect_material_expressions(n_mul, "", nz_add, "B")

    p_thresh = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, X0 - 240, Y0 + 220)
    p_thresh.set_editor_property("parameter_name", "SnowThreshold")
    p_thresh.set_editor_property("default_value", default_thresh)
    sub_t = MEL.create_material_expression(mat, unreal.MaterialExpressionSubtract, X0 - 80, Y0 + 100)
    MEL.connect_material_expressions(nz_add, "", sub_t, "A")
    MEL.connect_material_expressions(p_thresh, "", sub_t, "B")

    p_cont = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, X0 - 80, Y0 + 240)
    p_cont.set_editor_property("parameter_name", "SnowContrast")
    p_cont.set_editor_property("default_value", default_contrast)
    mul_c = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, X0 + 80, Y0 + 100)
    MEL.connect_material_expressions(sub_t, "", mul_c, "A")
    MEL.connect_material_expressions(p_cont, "", mul_c, "B")

    sat = MEL.create_material_expression(mat, unreal.MaterialExpressionSaturate, X0 + 220, Y0 + 100)
    MEL.connect_material_expressions(mul_c, "", sat, "")

    p_amt = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, X0 + 220, Y0 + 240)
    p_amt.set_editor_property("parameter_name", "SnowAmount")
    p_amt.set_editor_property("default_value", default_amount)
    snow_mask = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, X0 + 380, Y0 + 120)
    MEL.connect_material_expressions(sat, "", snow_mask, "A")
    MEL.connect_material_expressions(p_amt, "", snow_mask, "B")

    p_col = MEL.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, X0 + 380, Y0 - 120)
    p_col.set_editor_property("parameter_name", "SnowColor")
    p_col.set_editor_property("default_value", unreal.LinearColor(0.82, 0.86, 0.92, 1.0))

    lerp_bc = MEL.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, X0 + 620, Y0 - 40)
    MEL.connect_material_expressions(bc_node, bc_out, lerp_bc, "A")
    MEL.connect_material_expressions(p_col, "", lerp_bc, "B")
    MEL.connect_material_expressions(snow_mask, "", lerp_bc, "Alpha")
    MEL.connect_material_property(lerp_bc, "", unreal.MaterialProperty.MP_BASE_COLOR)

    if rg_node:
        p_rg = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, X0 + 380, Y0 + 360)
        p_rg.set_editor_property("parameter_name", "SnowRoughness")
        p_rg.set_editor_property("default_value", default_rough)
        lerp_rg = MEL.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, X0 + 620, Y0 + 220)
        MEL.connect_material_expressions(rg_node, rg_out, lerp_rg, "A")
        MEL.connect_material_expressions(p_rg, "", lerp_rg, "B")
        MEL.connect_material_expressions(snow_mask, "", lerp_rg, "Alpha")
        MEL.connect_material_property(lerp_rg, "", unreal.MaterialProperty.MP_ROUGHNESS)

    MEL.recompile_material(mat)
    EAL.save_asset(mat_path)
    print(f"Added World-Space Snow to {mat.get_name()} (SnowAmount={default_amount})")
    return True

add_world_snow_to_master("/Game/SektorC/Materials/Foliage/M_Foliage_Bark_Realistic", 0.62, 0.56, 6.5, 0.72, 0.015, 0.14)
add_world_snow_to_master("/Game/SektorC/Materials/Foliage/M_Foliage_Leaf_Realistic", 0.00, 0.24, 4.5, 0.72, 0.012, 0.16)

# ------------------------------------------------------------------
# 2. UPGRADE WINTER FOLIAGE MATERIAL INSTANCES
# ------------------------------------------------------------------
t_con_d = EAL.load_asset("/Game/SektorC/Materials/Textures/Foliage_UltraHD/T_Twig_Conifer_D")
t_con_n = EAL.load_asset("/Game/SektorC/Materials/Textures/Foliage_UltraHD/T_Twig_Conifer_N")
t_con_r = EAL.load_asset("/Game/SektorC/Materials/Textures/Foliage_UltraHD/T_Twig_Conifer_R")

for mi_path, tint, snow_amt, snow_th in [
    ("/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Winter", unreal.LinearColor(0.58, 0.68, 0.60, 1.0), 0.85, 0.22),
    ("/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Kiefer_Winter", unreal.LinearColor(0.64, 0.74, 0.60, 1.0), 0.82, 0.24),
]:
    mi = EAL.load_asset(mi_path)
    if mi:
        MEL.set_material_instance_texture_parameter_value(mi, "LeafDetailAlbedo", t_con_d)
        MEL.set_material_instance_texture_parameter_value(mi, "LeafDetailNormal", t_con_n)
        MEL.set_material_instance_texture_parameter_value(mi, "LeafDetailRoughness", t_con_r)
        MEL.set_material_instance_vector_parameter_value(mi, "LeafTint", tint)
        MEL.set_material_instance_scalar_parameter_value(mi, "WindAmplitude", 0.14)
        MEL.set_material_instance_scalar_parameter_value(mi, "SubsurfaceStrength", 0.22)
        MEL.set_material_instance_scalar_parameter_value(mi, "SnowAmount", snow_amt)
        MEL.set_material_instance_scalar_parameter_value(mi, "SnowThreshold", snow_th)
        MEL.set_material_instance_scalar_parameter_value(mi, "SnowContrast", 4.5)
        MEL.update_material_instance(mi)
        EAL.save_asset(mi_path)
        print(f"Upgraded {mi.get_name()} with UltraHD Conifer Twig textures + World Snow")

mi_zw = EAL.load_asset("/Game/SektorC/Materials/Foliage/MI_Bark_Zweige_Winter")
if mi_zw:
    MEL.set_material_instance_scalar_parameter_value(mi_zw, "SnowAmount", 0.70)
    MEL.set_material_instance_scalar_parameter_value(mi_zw, "SnowThreshold", 0.48)
    MEL.set_material_instance_scalar_parameter_value(mi_zw, "SnowContrast", 5.5)
    MEL.update_material_instance(mi_zw)
    EAL.save_asset("/Game/SektorC/Materials/Foliage/MI_Bark_Zweige_Winter")
    print("Upgraded MI_Bark_Zweige_Winter with winter frost/snow")

# ------------------------------------------------------------------
# 3. IMPORT ALL 12 ULTRAHD WINTER FBX FILES
# ------------------------------------------------------------------
SLOT_TO_MAT = {
    "M_Rinde_Birke":         "/Game/SektorC/Materials/Foliage/MI_Bark_Rinde_Birke",
    "M_Rinde_Jung":          "/Game/SektorC/Materials/Foliage/MI_Bark_Rinde_Jung",
    "M_Rinde_Kastanie":      "/Game/SektorC/Materials/Foliage/MI_Bark_Rinde_Kastanie",
    "M_Rinde_Kiefer":        "/Game/SektorC/Materials/Foliage/MI_Bark_Rinde_Kiefer",
    "M_Rinde_Dunkel":        "/Game/SektorC/Materials/Foliage/MI_Bark_Rinde_Dunkel",
    "M_Rinde_Mittel":        "/Game/SektorC/Materials/Foliage/MI_Bark_Rinde_Mittel",
    "M_Rinde_Linde":         "/Game/SektorC/Materials/Foliage/MI_Bark_Rinde_Linde",
    "M_Rinde_Nadel":         "/Game/SektorC/Materials/Foliage/MI_Bark_Rinde_Nadel",
    "M_Rinde_Obst":          "/Game/SektorC/Materials/Foliage/MI_Bark_Rinde_Obst",
    "M_Rinde_Pappel":        "/Game/SektorC/Materials/Foliage/MI_Bark_Rinde_Pappel",
    "M_Rinde_Weide":         "/Game/SektorC/Materials/Foliage/MI_Bark_Rinde_Weide",
    "M_Holz_Strauch":        "/Game/SektorC/Materials/Foliage/MI_Bark_Holz_Strauch",
    "M_Zweige_Winter":       "/Game/SektorC/Materials/Foliage/MI_Bark_Zweige_Winter",
    "M_Nadel_Winter":        "/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Winter",
    "M_Nadel_Kiefer_Winter": "/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Kiefer_Winter",
}

fbx_dir = r"D:\SektorC\Assets\Foliage_UltraHD\models_winter"
fbx_files = sorted(glob.glob(os.path.join(fbx_dir, "SM_*_Winter.fbx")))

tasks = []
for fpath in fbx_files:
    name = os.path.splitext(os.path.basename(fpath))[0]
    task = unreal.AssetImportTask()
    task.filename = fpath
    task.destination_path = "/Game/SektorC/Foliage/Winter"
    task.destination_name = name
    task.automated = True
    task.replace_existing = True
    task.save = False

    opts = unreal.FbxImportUI()
    opts.import_mesh = True
    opts.import_materials = False
    opts.import_textures = False
    opts.import_as_skeletal = False
    opts.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    opts.static_mesh_import_data.combine_meshes = True
    opts.static_mesh_import_data.auto_generate_collision = False
    opts.static_mesh_import_data.build_nanite = True
    opts.static_mesh_import_data.generate_lightmap_u_vs = False
    task.options = opts
    tasks.append(task)

print(f"Importing {len(tasks)} UltraHD Winter FBX files...")
TOOLS.import_asset_tasks(tasks)

# ------------------------------------------------------------------
# 4. ASSIGN MATERIALS, ENABLE NANITE, COPY TRUNK CAPSULE COLLISIONS
# ------------------------------------------------------------------
report = []
for fpath in fbx_files:
    w_name = os.path.splitext(os.path.basename(fpath))[0]
    s_name = w_name.replace("_Winter", "_Sommer")
    w_path = f"/Game/SektorC/Foliage/Winter/{w_name}"
    s_path = f"/Game/SektorC/Foliage/Sommer/{s_name}"

    sm_w = EAL.load_asset(w_path)
    sm_s = EAL.load_asset(s_path)
    if not sm_w:
        print(f"ERROR: failed to load {w_path}")
        continue

    # Ensure Nanite enabled
    ns = sm_w.get_editor_property("nanite_settings")
    ns.set_editor_property("enabled", True)
    sm_w.set_editor_property("nanite_settings", ns)

    # Assign materials by slot name
    assigned = []
    for i, slot in enumerate(sm_w.static_materials):
        sname = str(slot.material_slot_name)
        mpath = SLOT_TO_MAT.get(sname)
        if mpath:
            m_obj = EAL.load_asset(mpath)
            if m_obj:
                sm_w.set_material(i, m_obj)
                assigned.append(f"{sname}->{m_obj.get_name()}")
            else:
                assigned.append(f"{sname}->MISSING_ASSET")
        else:
            assigned.append(f"{sname}->UNMAPPED")

    # Copy exact trunk simple collision capsule(s) from SM_*_Sommer
    SML.remove_collisions(sm_w)
    bs_w = sm_w.get_editor_property("body_setup")
    bs_s = sm_s.get_editor_property("body_setup") if sm_s else None
    caps_copied = 0
    if bs_w and bs_s:
        agg_s = bs_s.get_editor_property("agg_geom")
        caps_s = agg_s.get_editor_property("sphyl_elems")
        agg_w = bs_w.get_editor_property("agg_geom")
        new_caps = []
        for cap in caps_s:
            nc = unreal.KSphylElem()
            nc.set_editor_property("center", cap.get_editor_property("center"))
            nc.set_editor_property("rotation", cap.get_editor_property("rotation"))
            nc.set_editor_property("radius", cap.get_editor_property("radius"))
            nc.set_editor_property("length", cap.get_editor_property("length"))
            new_caps.append(nc)
            caps_copied += 1
        agg_w.set_editor_property("sphyl_elems", new_caps)
        bs_w.set_editor_property("agg_geom", agg_w)
        bs_w.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
        sm_w.set_editor_property("body_setup", bs_w)

    sm_w.modify()
    EAL.save_asset(w_path)

    b = sm_w.get_bounding_box()
    report.append({
        "name": w_name,
        "tris": sm_w.get_num_triangles(0),
        "verts": SML.get_number_verts(sm_w, 0),
        "nanite": bool(sm_w.get_editor_property("nanite_settings").get_editor_property("enabled")),
        "z": [round(b.min.z, 1), round(b.max.z, 1)],
        "xy": [round(b.max.x - b.min.x, 1), round(b.max.y - b.min.y, 1)],
        "caps": caps_copied,
        "mats": assigned,
    })

# ------------------------------------------------------------------
# 5. REFRESH HISMs IN L_SCHLOSSBERG & SAVE EVERYTHING
# ------------------------------------------------------------------
hism_report = []
for act in EAS.get_all_level_actors():
    for c in act.get_components_by_class(unreal.InstancedStaticMeshComponent):
        sm = c.get_editor_property("static_mesh")
        if sm and sm.get_name().endswith("_Winter") and ("Baum" in sm.get_name() or "Gebuesch" in sm.get_name()):
            c.modify(); c.set_static_mesh(sm)
            hism_report.append({
                "actor": act.get_actor_label(),
                "mesh": sm.get_name(),
                "tris": sm.get_num_triangles(0),
                "instances": c.get_instance_count(),
                "coll": str(c.get_collision_profile_name()),
            })

# Save level and any remaining dirty packages
ELL.save_current_level()
dirty = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
if dirty or dirty_maps:
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_after = len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()) + len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())

print("IMPORT_REPORT_START")
print(json.dumps({
    "elapsed_s": round(time.time() - t0, 1),
    "meshes": report,
    "hisams": hism_report,
    "total_instances": sum(h["instances"] for h in hism_report),
    "dirty_after": dirty_after,
}, indent=2))
print("IMPORT_REPORT_END")



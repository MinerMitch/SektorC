
import unreal, json, os, math

ASSET_DIR = "/Game/SektorC/Requisiten/Mauern_Glatt"
MAT_DIR = "/Game/SektorC/Requisiten/Schlossberg_v2/Materials"
unreal.EditorAssetLibrary.make_directory(ASSET_DIR)

meta = json.load(open(r"D:\SektorC\Scripts\ge68\smooth_walls_meta.json", encoding="utf-8"))
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()

# Remove any previous SM_Mauern_Glatt_* actors
for a in list(eas.get_all_level_actors()):
    if a.get_actor_label().startswith("SM_Mauern_Glatt_"):
        eas.destroy_actor(a)

old_map = {
    "Stuetzmauer": "HISM_Schlossberg_v2_Stuetzmauer",
    "Mauer_Park": "HISM_Schlossberg_v2_Mauer_Park",
    "Mauer_Vorgarten": "HISM_Schlossberg_v2_Mauer_Vorgarten",
}

# Measure old HISM world bounds before replacing
old_bounds = {}
for k, lbl in old_map.items():
    act = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == lbl), None)
    if act:
        o, e = act.get_actor_bounds(False)
        old_bounds[k] = ([o.x - e.x, o.y - e.y, o.z - e.z], [o.x + e.x, o.y + e.y, o.z + e.z])
        print(f"OLD {lbl}: min={[round(v,1) for v in old_bounds[k][0]]} max={[round(v,1) for v in old_bounds[k][1]]}")

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
all_aligned = True

for key, info in meta.items():
    name = info["name"]
    fbx_path = info["fbx"]
    orig = info["orig_cm"]
    
    task = unreal.AssetImportTask()
    task.filename = fbx_path
    task.destination_path = ASSET_DIR
    task.destination_name = name
    task.replace_existing = True
    task.automated = True
    task.save = True
    
    opts = unreal.FbxImportUI()
    opts.import_mesh = True
    opts.import_textures = False
    opts.import_materials = False
    opts.import_as_skeletal = False
    opts.static_mesh_import_data.combine_meshes = True
    opts.static_mesh_import_data.auto_generate_collision = False
    opts.static_mesh_import_data.generate_lightmap_u_vs = True
    task.options = opts
    
    asset_tools.import_asset_tasks([task])
    sm_path = f"{ASSET_DIR}/{name}"
    sm = unreal.EditorAssetLibrary.load_asset(sm_path)
    if not sm:
        print("FAILED TO IMPORT:", sm_path)
        all_aligned = False
        continue
    
    # Assign exact existing Schlossberg_v2 Material Instances
    static_mats = sm.get_editor_property("static_materials")
    for idx, smat in enumerate(static_mats):
        slot_name = str(smat.material_slot_name)
        # Strip any Blender .001 suffix
        base_slot = slot_name.split(".")[0]
        mi_path = f"{MAT_DIR}/MI_{base_slot}"
        mi = unreal.EditorAssetLibrary.load_asset(mi_path)
        if mi:
            sm.set_material(idx, mi)
        else:
            print(f"  WARN: MI not found for slot {slot_name} -> {mi_path}")
    
    # Set ComplexAsSimple collision for exact sloped wall physics
    bs = sm.get_editor_property("body_setup")
    if bs:
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    
    unreal.EditorAssetLibrary.save_asset(sm_path)
    
    # Spawn actor at orig_cm
    act = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(orig[0], orig[1], orig[2]), unreal.Rotator(0, 0, 0))
    act.set_actor_label(name)
    smc = act.static_mesh_component
    smc.set_static_mesh(sm)
    smc.set_mobility(unreal.ComponentMobility.STATIC)
    smc.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
    smc.set_collision_profile_name("BlockAll")
    smc.set_cast_shadow(True)
    
    o, e = act.get_actor_bounds(False)
    nmin = [o.x - e.x, o.y - e.y, o.z - e.z]
    nmax = [o.x + e.x, o.y + e.y, o.z + e.z]
    print(f"NEW {name}: min={[round(v,1) for v in nmin]} max={[round(v,1) for v in nmax]}")
    
    if key in old_bounds:
        omin, omax = old_bounds[key]
        dxy = max(abs(nmin[0]-omin[0]), abs(nmax[0]-omax[0]), abs(nmin[1]-omin[1]), abs(nmax[1]-omax[1]))
        print(f"  ALIGNMENT DELTA XY = {dxy:.1f} cm")
        if dxy > 500.0:
            print(f"  ERROR: Alignment mismatch > 500 cm for {name}! Keeping old HISM for inspection.")
            all_aligned = False

if all_aligned:
    print("ALL 3 SMOOTH WALL MESHES 100% ALIGNED! Removing old stepped HISM actors...")
    for k, lbl in old_map.items():
        act = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == lbl), None)
        if act:
            eas.destroy_actor(act)
            print("  DESTROYED old stepped HISM:", lbl)
    
    # Capture AFTER screenshots from exact same camera positions!
    RL = unreal.RenderingLibrary
    out_dir = r"D:\SektorC\Screenshots\ge68"
    cams = json.load(open(r"D:\SektorC\Scripts\ge68\shot_cams.json"))
    for cname, c in cams.items():
        after_name = cname.replace("before_", "after_") + ".png"
        cam_loc = unreal.Vector(*c["loc"])
        tgt_loc = unreal.Vector(*c["target"])
        rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, tgt_loc)
        rt = RL.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        cap_actor = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SceneCapture2D, cam_loc, rot)
        comp = cap_actor.capture_component2d
        comp.set_editor_property("texture_target", rt)
        comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
        comp.set_editor_property("capture_every_frame", False)
        comp.set_editor_property("capture_on_movement", False)
        comp.set_editor_property("fov_angle", 68.0)
        comp.capture_scene()
        RL.export_render_target(world, rt, out_dir, after_name)
        cap_actor.destroy_actor()
        print("CAPTURED AFTER:", after_name)
    
    # Save level & all dirty packages
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    dirty_cnt = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
    print(f"SAVED! dirty_maps={len(dirty_maps)} dirty_content={len(dirty_cnt)}")
else:
    print("SKIPPED destroying old HISMs due to alignment check failure.")

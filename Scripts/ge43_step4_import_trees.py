import unreal, json, os

ASSET_TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary
SMES = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

with open(r"D:\SektorC\Scripts\ge43_sommer_info.json", "r", encoding="utf-8") as f:
    SOMMER_INFO = json.load(f)

# 1. Import all 12 HD OBJs replacing existing /Game/SektorC/Foliage/Sommer/SM_*
tasks = []
for info in SOMMER_INFO:
    name = info["name"]
    obj_path = os.path.join(r"D:\SektorC\Assets\Foliage_HD", f"{name}.obj")
    task = unreal.AssetImportTask()
    task.filename = obj_path
    task.destination_path = "/Game/SektorC/Foliage/Sommer"
    task.destination_name = name
    task.replace_existing = True
    task.automated = True
    task.save = False
    opts = unreal.FbxImportUI()
    opts.import_mesh = True
    opts.import_textures = False
    opts.import_materials = False
    opts.import_as_skeletal = False
    opts.static_mesh_import_data.combine_meshes = True
    opts.static_mesh_import_data.auto_generate_collision = False
    opts.static_mesh_import_data.import_uniform_scale = 1.0
    opts.static_mesh_import_data.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    task.options = opts
    tasks.append(task)

ASSET_TOOLS.import_asset_tasks(tasks)

# 2. Restore exact materials, enable Nanite, restore exact slender trunk capsule collision, and save
for info in SOMMER_INFO:
    name = info["name"]
    asset_path = f"/Game/SektorC/Foliage/Sommer/{name}"
    sm = EAL.load_asset(asset_path)
    if not sm:
        raise RuntimeError(f"Failed to load {asset_path}")

    # Restore material slots matching slot_name -> original MI
    mat_by_slot_name = {m["slot_name"]: m["mat_path"] for m in info["materials"]}
    mat_by_idx = {m["slot"]: m["mat_path"] for m in info["materials"]}
    cur_mats = sm.get_editor_property("static_materials")
    for idx, sm_slot in enumerate(cur_mats):
        sname = str(sm_slot.material_slot_name)
        mpath = mat_by_slot_name.get(sname) or mat_by_idx.get(idx)
        if mpath:
            mi = EAL.load_asset(mpath.split(".")[0])
            if mi:
                sm.set_material(idx, mi)

    # Enable Nanite
    ns = sm.get_editor_property("nanite_settings")
    ns.enabled = True
    sm.set_editor_property("nanite_settings", ns)

    # Restore exact slender trunk capsule collision (or NoCollision for Gebuesch)
    SMES.remove_collisions(sm)
    bs = sm.get_editor_property("body_setup")
    if bs:
        ag = bs.get_editor_property("agg_geom")
        new_caps = []
        for c in info["capsules"]:
            cap = unreal.KSphylElem()
            cap.set_editor_property("center", unreal.Vector(c["center"][0], c["center"][1], c["center"][2]))
            cap.set_editor_property("radius", float(c["r"]))
            cap.set_editor_property("length", float(c["len"]))
            new_caps.append(cap)
        ag.set_editor_property("sphyl_elems", new_caps)
        bs.set_editor_property("agg_geom", ag)
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
        sm.set_editor_property("body_setup", bs)

    EAL.save_asset(asset_path)

    # Verify
    b = sm.get_bounding_box()
    sz = b.max - b.min
    n_caps = len(sm.get_editor_property("body_setup").get_editor_property("agg_geom").get_editor_property("sphyl_elems"))
    final_mats = [s.material_interface.get_name() if s.material_interface else "NONE" for s in sm.get_editor_property("static_materials")]
    print(f"UPGRADED {name}: {info['tris']}->{sm.get_num_triangles(0)} tris | size=[{sz.x:.0f},{sz.y:.0f},{sz.z:.0f}] minZ={b.min.z:.0f} | nanite={sm.get_editor_property('nanite_settings').enabled} | caps={n_caps} | mats={final_mats}")

print("STEP4_DONE")

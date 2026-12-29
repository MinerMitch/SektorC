
import unreal, json

eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

fbx_path = r"D:\SektorC\Generated\Gebaeude_Photoreal\SM_Gebaeude_v6_Fassaden_Sockel_Fixed.fbx"
dest_path = "/Game/SektorC/Map/Gebaeude_Photoreal"
asset_name = "SM_Gebaeude_v6_Fassaden_Sockel_Fixed"
orig_path = "/Game/SektorC/Map/Gebaeude_v6/SM_Gebaeude_v6_Fassaden_Sockel"

orig_sm = unreal.load_asset(orig_path)
orig_b = orig_sm.get_bounding_box()
orig_tris = orig_sm.get_num_triangles(0)
orig_slots = [str(m.material_slot_name) for m in orig_sm.get_editor_property("static_materials")]

task = unreal.AssetImportTask()
task.filename = fbx_path
task.destination_path = dest_path
task.destination_name = asset_name
task.replace_existing = True
task.automated = True
task.save = True

opts = unreal.FbxImportUI()
opts.import_mesh = True
opts.import_textures = False
opts.import_materials = False
opts.import_as_skeletal = False
opts.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
opts.static_mesh_import_data.combine_meshes = True
opts.static_mesh_import_data.auto_generate_collision = False
opts.static_mesh_import_data.generate_lightmap_u_vs = False
opts.static_mesh_import_data.build_nanite = False
task.options = opts

unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

new_path = f"{dest_path}/{asset_name}"
new_sm = unreal.load_asset(new_path)
if not new_sm:
    raise RuntimeError(f"Import failed: {new_path}")

new_b = new_sm.get_bounding_box()
new_tris = new_sm.get_num_triangles(0)
new_slots = [str(m.material_slot_name) for m in new_sm.get_editor_property("static_materials")]

bbox_diff = max(
    abs(orig_b.min.x - new_b.min.x), abs(orig_b.min.y - new_b.min.y), abs(orig_b.min.z - new_b.min.z),
    abs(orig_b.max.x - new_b.max.x), abs(orig_b.max.y - new_b.max.y), abs(orig_b.max.z - new_b.max.z),
)

report = {
    "orig_tris": orig_tris, "new_tris": new_tris,
    "orig_bbox_min": [orig_b.min.x, orig_b.min.y, orig_b.min.z],
    "orig_bbox_max": [orig_b.max.x, orig_b.max.y, orig_b.max.z],
    "new_bbox_min": [new_b.min.x, new_b.min.y, new_b.min.z],
    "new_bbox_max": [new_b.max.x, new_b.max.y, new_b.max.z],
    "bbox_max_diff_cm": bbox_diff,
    "slots_match": (orig_slots == new_slots),
    "orig_slots": orig_slots,
    "new_slots": new_slots,
}

if bbox_diff < 2.0 and orig_slots == new_slots and orig_tris == new_tris:
    # Match collision, lightmap, nanite, and default static materials
    bs = new_sm.get_editor_property("body_setup")
    if bs:
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    new_sm.set_editor_property("light_map_resolution", 4)
    new_sm.set_editor_property("light_map_coordinate_index", 0)
    # Copy default static material references from original mesh
    orig_mats = orig_sm.get_editor_property("static_materials")
    new_mats = new_sm.get_editor_property("static_materials")
    for i in range(len(new_mats)):
        new_mats[i].material_interface = orig_mats[i].material_interface
    new_sm.set_editor_property("static_materials", new_mats)
    eal.save_asset(new_path, only_if_is_dirty=False)

    # Swap actor SM_Gebaeude_v6_Fassaden_Sockel in L_Schlossberg and preserve exact 13 actor materials
    swapped = False
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == "SM_Gebaeude_v6_Fassaden_Sockel":
            smc = a.get_component_by_class(unreal.StaticMeshComponent)
            if smc:
                cur_mats = [smc.get_material(i) for i in range(smc.get_num_materials())]
                smc.set_static_mesh(new_sm)
                for i, m in enumerate(cur_mats):
                    if m:
                        smc.set_material(i, m)
                a.modify()
                swapped = True
                report["actor_swapped"] = a.get_name()
                report["actor_mat_count"] = smc.get_num_materials()
                # Double check TwoSided on slot 2
                m2 = smc.get_material(2)
                report["slot2_mat"] = m2.get_path_name() if m2 else None
                if isinstance(m2, unreal.MaterialInstance):
                    bm = m2.get_base_material()
                    report["slot2_base_two_sided"] = bool(bm.get_editor_property("two_sided")) if bm else None
                break
    report["swapped"] = swapped
    # Save all dirty packages & maps
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
    dm = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    report["dirty_content"] = len(dc)
    report["dirty_maps"] = len(dm)
else:
    report["swapped"] = False
    report["abort_reason"] = "Mismatch in bbox, slots, or tris!"

print("UE_IMPORT_JSON:" + json.dumps(report, indent=2))

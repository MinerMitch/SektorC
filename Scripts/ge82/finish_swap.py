
import unreal, json

eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

orig_path = "/Game/SektorC/Map/Gebaeude_v6/SM_Gebaeude_v6_Fassaden_Sockel"
new_path = "/Game/SektorC/Map/Gebaeude_Photoreal/SM_Gebaeude_v6_Fassaden_Sockel_Fixed"

orig_sm = unreal.load_asset(orig_path)
new_sm = unreal.load_asset(new_path)

orig_b = orig_sm.get_bounding_box()
new_b = new_sm.get_bounding_box()
bbox_diff = max(
    abs(orig_b.min.x - new_b.min.x), abs(orig_b.min.y - new_b.min.y), abs(orig_b.min.z - new_b.min.z),
    abs(orig_b.max.x - new_b.max.x), abs(orig_b.max.y - new_b.max.y), abs(orig_b.max.z - new_b.max.z),
)

# Match collision, lightmap, and default static materials
bs = new_sm.get_editor_property("body_setup")
if bs:
    bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
new_sm.set_editor_property("light_map_resolution", 4)
new_sm.set_editor_property("light_map_coordinate_index", 0)

orig_mats = orig_sm.get_editor_property("static_materials")
for i in range(len(orig_mats)):
    mi = orig_mats[i].material_interface
    if mi:
        new_sm.set_material(i, mi)

eal.save_asset(new_path, only_if_is_dirty=False)

# Swap actor SM_Gebaeude_v6_Fassaden_Sockel in L_Schlossberg and preserve exact 13 actor materials
report = {
    "orig_tris": orig_sm.get_num_triangles(0),
    "new_tris": new_sm.get_num_triangles(0),
    "bbox_max_diff_cm": bbox_diff,
    "swapped": False,
}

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
            report["swapped"] = True
            report["actor_name"] = a.get_name()
            report["actor_mesh"] = smc.static_mesh.get_path_name()
            report["actor_mat_count"] = smc.get_num_materials()
            m2 = smc.get_material(2)
            report["slot2_mat"] = m2.get_path_name() if m2 else None
            if isinstance(m2, unreal.MaterialInstance):
                bm = m2.get_base_material()
                report["slot2_base_two_sided"] = bool(bm.get_editor_property("two_sided")) if bm else None
            break

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dm = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
report["dirty_content"] = len(dc)
report["dirty_maps"] = len(dm)

# Check where PPV_Noir_SektorC is and confirm tower world coordinates via line trace
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for cand_name, cx, cy in [("negY", 11450.0, -23180.0), ("posY", 11450.0, 23180.0)]:
    hit = unreal.SystemLibrary.line_trace_single(
        world,
        unreal.Vector(cx, cy, 8000.0),
        unreal.Vector(cx, cy, 0.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True, [], unreal.DrawDebugTrace.NONE, True
    )
    if hit:
        loc = hit.to_tuple()[4]
        actor = hit.to_tuple()[9]
        report[f"trace_{cand_name}"] = {"hit_z": round(loc.z, 1), "actor": actor.get_actor_label() if actor else None}
    else:
        report[f"trace_{cand_name}"] = None

print("UE_SWAP_JSON:" + json.dumps(report, indent=2))

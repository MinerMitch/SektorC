
import unreal, json

eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

mesh_path = "/Game/SektorC/Map/Gebaeude_v6/SM_Gebaeude_v6_Fassaden_Sockel"
sm = unreal.load_asset(mesh_path)
info = {}
if sm:
    info["mesh_path"] = sm.get_path_name()
    try:
        imp = sm.get_editor_property("asset_import_data")
        info["import_source"] = imp.get_first_filename() if imp else None
    except Exception as e:
        info["import_source_err"] = str(e)
    info["num_verts"] = sm.get_num_vertices(0)
    info["num_tris"] = sm.get_num_triangles(0)
    b = sm.get_bounding_box()
    info["bbox_min"] = [b.min.x, b.min.y, b.min.z]
    info["bbox_max"] = [b.max.x, b.max.y, b.max.z]
    try:
        ns = sm.get_editor_property("nanite_settings")
        info["nanite_enabled"] = bool(ns.enabled)
    except Exception as e:
        info["nanite_err"] = str(e)
    try:
        bs = sm.get_editor_property("body_setup")
        info["collision_trace_flag"] = str(bs.get_editor_property("collision_trace_flag")) if bs else None
    except Exception as e:
        info["coll_err"] = str(e)
    try:
        info["light_map_resolution"] = sm.get_editor_property("light_map_resolution")
        info["light_map_coordinate_index"] = sm.get_editor_property("light_map_coordinate_index")
    except Exception as e:
        info["lm_err"] = str(e)
    mats = sm.get_editor_property("static_materials")
    info["static_materials"] = []
    for i, m in enumerate(mats):
        mi = m.material_interface
        info["static_materials"].append({
            "idx": i,
            "slot": str(m.material_slot_name),
            "mat": mi.get_path_name() if mi else None,
        })

actors = []
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    smc = a.get_component_by_class(unreal.StaticMeshComponent)
    if smc and smc.static_mesh and "Fassaden_Sockel" in smc.static_mesh.get_name():
        t = a.get_actor_transform()
        ov = []
        for i in range(smc.get_num_materials()):
            m = smc.get_material(i)
            ov.append({"idx": i, "mat": m.get_path_name() if m else None})
        actors.append({
            "label": lbl,
            "name": a.get_name(),
            "mesh": smc.static_mesh.get_path_name(),
            "loc": [t.translation.x, t.translation.y, t.translation.z],
            "rot": [t.rotation.rotator().pitch, t.rotation.rotator().yaw, t.rotation.rotator().roll],
            "scale": [t.scale3d.x, t.scale3d.y, t.scale3d.z],
            "materials": ov,
        })
info["actors"] = actors

ts_info = {}
for mpath in [
    "/Game/SektorC/Materials/Sommer_v1/MI_Geb6_Sandstein_Kirche_Sommer",
    "/Game/SektorC/Materials/Photoreal_v1/MI_Geb6_Sandstein_Kirche_Sommer",
]:
    if eal.does_asset_exist(mpath):
        m = unreal.load_asset(mpath)
        entry = {"class": m.get_class().get_name()}
        if isinstance(m, unreal.MaterialInstance):
            bpo = m.get_editor_property("base_property_overrides")
            entry["bpo_str"] = str(bpo)
            p = m.get_base_material()
            entry["base_mat"] = p.get_path_name() if p else None
            if p:
                entry["base_two_sided"] = bool(p.get_editor_property("two_sided"))
        ts_info[mpath] = entry
info["two_sided_check"] = ts_info

print("GE82_INSPECT_JSON:" + json.dumps(info, indent=2))

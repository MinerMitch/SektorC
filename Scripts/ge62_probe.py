
import unreal, json

EAL = unreal.EditorAssetLibrary
SML = unreal.StaticMeshEditorSubsystem()
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

out = {"sommer": [], "winter": [], "hisams": [], "materials": []}

for folder, key in [("/Game/SektorC/Foliage/Sommer", "sommer"), ("/Game/SektorC/Foliage/Winter", "winter")]:
    assets = sorted(EAL.list_assets(folder, recursive=False))
    for a in assets:
        sm = EAL.load_asset(a)
        if not isinstance(sm, unreal.StaticMesh):
            continue
        tris = SML.get_number_verts(sm, 0)
        try:
            num_lods = sm.get_num_lods()
            num_tris = sm.get_num_triangles(0)
        except Exception:
            num_lods = -1
            num_tris = -1
        b = sm.get_bounding_box()
        mats = []
        for i, ms in enumerate(sm.static_materials):
            m = ms.material_interface
            mats.append({
                "idx": i,
                "slot": str(ms.material_slot_name),
                "mat": m.get_path_name() if m else None
            })
        body = sm.get_editor_property("body_setup")
        coll = {}
        if body:
            agg = body.get_editor_property("agg_geom")
            coll = {
                "capsules": len(agg.get_editor_property("sphyl_elems")),
                "boxes": len(agg.get_editor_property("box_elems")),
                "spheres": len(agg.get_editor_property("sphere_elems")),
                "convex": len(agg.get_editor_property("convex_elems")),
                "trace_flag": str(body.get_editor_property("collision_trace_flag")),
            }
        nanite = False
        try:
            ns = sm.get_editor_property("nanite_settings")
            nanite = bool(ns.get_editor_property("enabled"))
        except Exception:
            pass
        out[key].append({
            "name": sm.get_name(),
            "path": sm.get_path_name(),
            "verts0": tris,
            "tris0": num_tris,
            "lods": num_lods,
            "nanite": nanite,
            "min": [round(b.min.x,1), round(b.min.y,1), round(b.min.z,1)],
            "max": [round(b.max.x,1), round(b.max.y,1), round(b.max.z,1)],
            "mats": mats,
            "coll": coll,
        })

for act in EAS.get_all_level_actors():
    comps = act.get_components_by_class(unreal.InstancedStaticMeshComponent)
    for c in comps:
        sm = c.get_editor_property("static_mesh")
        if sm and ("Baum" in sm.get_name() or "Gebuesch" in sm.get_name() or "Foliage" in sm.get_path_name()):
            out["hisams"].append({
                "actor": act.get_actor_label(),
                "comp": c.get_name(),
                "mesh": sm.get_name(),
                "mesh_path": sm.get_path_name(),
                "instances": c.get_instance_count(),
                "coll_profile": str(c.get_collision_profile_name()),
            })

for a in sorted(EAL.list_assets("/Game/SektorC/Materials/Foliage", recursive=True)):
    out["materials"].append(a)

print("PROBE_JSON_START")
print(json.dumps(out, indent=2))
print("PROBE_JSON_END")


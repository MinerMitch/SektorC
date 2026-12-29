import json
import unreal

actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()

lamps_data = {"hisims": [], "other_actors": []}

for a in actors:
    lbl = a.get_actor_label()
    cls = a.get_class().get_name()
    if "laterne" in lbl.lower():
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            sm = c.static_mesh
            bb = sm.get_bounding_box() if sm else None
            cnt = c.get_instance_count()
            mats = [f"{i}:{c.get_material(i).get_name() if c.get_material(i) else 'None'}" for i in range(c.get_num_materials())]
            insts = []
            for idx in range(cnt):
                t = c.get_instance_transform(idx, world_space=True)
                r = t.rotation.rotator()
                insts.append({
                    "idx": idx,
                    "x": t.translation.x, "y": t.translation.y, "z": t.translation.z,
                    "pitch": r.pitch, "yaw": r.yaw, "roll": r.roll,
                    "sx": t.scale3d.x, "sy": t.scale3d.y, "sz": t.scale3d.z,
                })
            at = a.get_actor_transform()
            ar = at.rotation.rotator()
            lamps_data["hisims"].append({
                "actor_label": lbl,
                "comp_name": c.get_name(),
                "mesh": sm.get_path_name() if sm else None,
                "actor_loc": [at.translation.x, at.translation.y, at.translation.z],
                "actor_rot": [ar.pitch, ar.yaw, ar.roll],
                "bbox_min": [bb.min.x, bb.min.y, bb.min.z] if bb else None,
                "bbox_max": [bb.max.x, bb.max.y, bb.max.z] if bb else None,
                "mats": mats,
                "count": cnt,
                "instances": insts,
            })
            print(f"HISM {lbl}: count={cnt} bbox=({bb.min.x:.1f},{bb.min.y:.1f},{bb.min.z:.1f})..({bb.max.x:.1f},{bb.max.y:.1f},{bb.max.z:.1f}) mats={mats}")
    elif any(k in lbl.lower() for k in ["strassen", "buerger", "fahrbahn", "gebaeude", "landmark", "landscape", "daynight", "schlossberg"]):
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        sm_info = []
        for c in comps:
            sm = c.static_mesh
            mats = [c.get_material(i).get_name() if c.get_material(i) else "None" for i in range(c.get_num_materials())]
            col = str(c.get_collision_enabled())
            sm_info.append({"mesh": sm.get_name() if sm else None, "col": col, "mats": mats[:10]})
        lamps_data["other_actors"].append({"label": lbl, "class": cls, "comps": sm_info})
        print(f"ACTOR {lbl} ({cls}): {sm_info}")

with open(r"D:\SektorC\Scripts\ge60_lamps_raw.json", "w", encoding="utf-8") as f:
    json.dump(lamps_data, f, indent=2)
print("SAVED ge60_lamps_raw.json")

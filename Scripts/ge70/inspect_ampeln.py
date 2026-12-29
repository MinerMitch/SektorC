import unreal, json, os

world = unreal.EditorLevelLibrary.get_editor_world()
print("WORLD:", world.get_name() if world else None)

actors = unreal.EditorLevelLibrary.get_all_level_actors()
print("TOTAL_ACTORS:", len(actors))

ampel_actors = []
mesh_info = {}

for a in actors:
    name = a.get_name()
    label = a.get_actor_label()
    cls = a.get_class().get_name()
    matched = any(k in (name + " " + label).lower() for k in ["ampel", "traffic", "signal", "lichtzeichen", "lsa"])
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    comp_data = []
    for c in comps:
        sm = c.static_mesh
        sm_path = sm.get_path_name() if sm else ""
        if any(k in sm_path.lower() for k in ["ampel", "traffic", "signal", "lsa"]):
            matched = True
        if matched:
            mats = []
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                mats.append(m.get_path_name() if m else None)
            inst_count = c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else 0
            comp_data.append({
                "comp_class": c.get_class().get_name(),
                "comp_name": c.get_name(),
                "sm_path": sm_path,
                "num_mats": c.get_num_materials(),
                "mats": mats,
                "inst_count": inst_count,
            })
            if sm and sm_path not in mesh_info:
                slots = []
                for s in sm.static_materials:
                    slots.append({
                        "slot_name": str(s.material_slot_name),
                        "mat": s.material_interface.get_path_name() if s.material_interface else None,
                    })
                bounds = sm.get_bounds()
                mesh_info[sm_path] = {
                    "slots": slots,
                    "origin": [bounds.origin.x, bounds.origin.y, bounds.origin.z],
                    "extent": [bounds.box_extent.x, bounds.box_extent.y, bounds.box_extent.z],
                }
    if matched:
        loc = a.get_actor_location()
        rot = a.get_actor_rotation()
        scale = a.get_actor_scale3d()
        ampel_actors.append({
            "name": name,
            "label": label,
            "class": cls,
            "loc": [round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)],
            "rot": [round(rot.pitch, 1), round(rot.yaw, 1), round(rot.roll, 1)],
            "scale": [round(scale.x, 2), round(scale.y, 2), round(scale.z, 2)],
            "comps": comp_data,
        })

# Also check DayNightManager actors in level
dn_actors = []
for a in actors:
    cls = a.get_class().get_name()
    if "daynight" in cls.lower() or "daynight" in a.get_actor_label().lower() or "sektorc" in cls.lower():
        dn_actors.append({"name": a.get_name(), "label": a.get_actor_label(), "class": cls})

out = {
    "ampel_count": len(ampel_actors),
    "mesh_info": mesh_info,
    "ampel_actors": ampel_actors,
    "dn_actors": dn_actors,
}
os.makedirs(r"D:\SektorC\Scripts\ge70", exist_ok=True)
with open(r"D:\SektorC\Scripts\ge70\ampeln_inspect.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("AMPEL_ACTORS:", len(ampel_actors))
print("UNIQUE_MESHES:", len(mesh_info))
for k, v in mesh_info.items():
    print("  MESH:", k, "SLOTS:", [(s["slot_name"], s["mat"]) for s in v["slots"]])
print("DN_ACTORS:", dn_actors)


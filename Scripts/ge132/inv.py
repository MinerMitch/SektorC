import unreal, json

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = ues.get_editor_world()
print("WORLD:", w.get_name(), "IN_PIE:", les.is_in_play_in_editor())

actors = eas.get_all_level_actors()
print("TOTAL ACTORS:", len(actors))

keys = ["a4", "a72", "autobahn", "kreuz", "leipzig", "ramp", "auffahrt", "abfahrt", "b95", "motorway", "brueck", "bridge", "strasse", "road", "highway", "chemnitz_mitte", "wittgensdorf", "salz", "as_"]
matched = []
for a in actors:
    lbl = a.get_actor_label()
    cls = a.get_class().get_name()
    sm_path = ""
    mats = []
    if isinstance(a, unreal.StaticMeshActor):
        smc = a.static_mesh_component
        if smc:
            sm = smc.static_mesh
            if sm:
                sm_path = sm.get_path_name()
            for i in range(smc.get_num_materials()):
                m = smc.get_material(i)
                mats.append(m.get_path_name() if m else "None")
    low_all = (lbl + " " + sm_path).lower()
    if any(k in low_all for k in keys):
        org, ext = a.get_actor_bounds(False)
        loc = a.get_actor_location()
        rot = a.get_actor_rotation()
        matched.append({
            "label": lbl,
            "class": cls,
            "hidden": a.is_hidden_ed(),
            "loc": [round(loc.x,1), round(loc.y,1), round(loc.z,1)],
            "rot": [round(rot.roll,1), round(rot.pitch,1), round(rot.yaw,1)],
            "min": [round(org.x-ext.x,1), round(org.y-ext.y,1), round(org.z-ext.z,1)],
            "max": [round(org.x+ext.x,1), round(org.y+ext.y,1), round(org.z+ext.z,1)],
            "mesh": sm_path,
            "mats": mats,
        })

out_p = "D:/SektorC/Scripts/ge132/road_inventory.json"
json.dump(matched, open(out_p, "w", encoding="utf-8"), indent=2)
print("MATCHED:", len(matched))
for m in matched:
    low = (m["label"] + " " + m["mesh"]).lower()
    if any(k in low for k in ["a4", "a72", "autobahn", "kreuz", "leipzig", "ramp", "b95", "motorway", "auffahrt", "abfahrt"]):
        ms = [x.split("/")[-1].split(".")[0] for x in m["mats"]]
        print(f"  {m['label']} | hid={m['hidden']} | x=[{m['min'][0]:.0f}..{m['max'][0]:.0f}] y=[{m['min'][1]:.0f}..{m['max'][1]:.0f}] z=[{m['min'][2]:.0f}..{m['max'][2]:.0f}] | mesh={m['mesh'].split('/')[-1].split('.')[0]} | mats={ms}")

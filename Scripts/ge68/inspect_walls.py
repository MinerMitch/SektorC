
import unreal, json, math

world = unreal.EditorLevelLibrary.get_editor_world()
print("WORLD:", world.get_name() if world else "NONE")

all_actors = unreal.EditorLevelLibrary.get_all_level_actors()
print("TOTAL_ACTORS:", len(all_actors))

wall_keywords = ["mauer", "wall", "stuetz", "stütz", "porphyr", "ufer", "vorgarten", "fence", "zaun", "brueck", "brücke", "hang"]

wall_actors = []
ism_summary = []

for a in all_actors:
    name = a.get_name()
    label = a.get_actor_label()
    cls = a.get_class().get_name()
    low = (name + " " + label).lower()
    
    # Check static mesh components and ISM/HISM components
    sm_comps = a.get_components_by_class(unreal.StaticMeshComponent)
    matched = any(k in low for k in wall_keywords)
    
    mesh_paths = []
    ism_counts = []
    for c in sm_comps:
        m = c.static_mesh
        mp = m.get_path_name() if m else ""
        if mp:
            mesh_paths.append(mp)
            if any(k in mp.lower() for k in wall_keywords):
                matched = True
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            cnt = c.get_instance_count()
            if cnt > 0:
                ism_counts.append((c.get_name(), c.get_class().get_name(), mp, cnt))
    
    if matched:
        loc = a.get_actor_location()
        rot = a.get_actor_rotation()
        scl = a.get_actor_scale3d()
        hidden = a.is_hidden_ed()
        wall_actors.append({
            "name": name,
            "label": label,
            "class": cls,
            "hidden_ed": hidden,
            "loc": [round(loc.x,1), round(loc.y,1), round(loc.z,1)],
            "rot": [round(rot.pitch,1), round(rot.yaw,1), round(rot.roll,1)],
            "scl": [round(scl.x,2), round(scl.y,2), round(scl.z,2)],
            "meshes": list(set(mesh_paths)),
            "isms": ism_counts,
        })

print("WALL_ACTORS_COUNT:", len(wall_actors))

# Group by class + primary mesh
by_mesh = {}
for wa in wall_actors:
    key = (wa["class"], wa["meshes"][0] if wa["meshes"] else "NONE", wa["hidden_ed"])
    by_mesh.setdefault(key, []).append(wa)

print("=== WALL ACTORS GROUPED BY (class, mesh, hidden_ed) ===")
for (cls, mp, hid), items in sorted(by_mesh.items(), key=lambda x: -len(x[1])):
    tot_inst = sum(sum(i[3] for i in it["isms"]) for it in items)
    sample_labels = [it["label"] for it in items[:4]]
    print(f"  count={len(items):4d} inst={tot_inst:5d} hid={str(hid):5s} cls={cls:25s} mesh={mp}  samples={sample_labels}")

# Detailed look at any ISM/HISM with walls
print("=== WALL ISMs DETAIL ===")
for wa in wall_actors:
    if wa["isms"]:
        print(f"  Actor={wa['label']} ({wa['name']}) hid={wa['hidden_ed']} loc={wa['loc']} isms={wa['isms']}")

# Save full wall_actors list to JSON for deeper analysis
with open(r"D:\SektorC\Scripts\ge68\wall_actors.json", "w", encoding="utf-8") as f:
    json.dump(wall_actors, f, indent=2)
print("SAVED wall_actors.json")

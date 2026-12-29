
import unreal, json

world = unreal.EditorLevelLibrary.get_editor_world()
print("WORLD:", world.get_path_name() if world else "NONE")

# 1. Inspect MPC_DayNight & MPC_SnowTracks
for mpc_path in ["/Game/SektorC/Materials/MPC_DayNight", "/Game/SektorC/Materials/MPC_SnowTracks"]:
    mpc = unreal.load_asset(mpc_path)
    if mpc:
        sp = mpc.get_editor_property("scalar_parameters")
        vp = mpc.get_editor_property("vector_parameters")
        s_params = [(str(p.get_editor_property("parameter_name")), p.get_editor_property("default_value")) for p in sp]
        v_params = [(str(p.get_editor_property("parameter_name")), (round(p.get_editor_property("default_value").r,3), round(p.get_editor_property("default_value").g,3), round(p.get_editor_property("default_value").b,3), round(p.get_editor_property("default_value").a,3))) for p in vp]
        print("MPC:", mpc_path)
        print("  SCALARS:", s_params)
        print("  VECTORS:", v_params)
    else:
        print("MPC MISSING:", mpc_path)

# 2. List assets in Winter_v2 folders
for folder in ["/Game/SektorC/Materials/Winter_v2", "/Game/SektorC/Textures/Winter_v2", "/Game/SektorC/Requisiten/Winter_v2"]:
    assets = unreal.EditorAssetLibrary.list_assets(folder, recursive=False)
    print(f"ASSETS {folder} ({len(assets)}):", [a.split("/")[-1] for a in assets])

# 3. Inspect actors in level: Buildings, Landmarks, Roads, Sidewalks, Lights, Sky/Sun
actors = unreal.EditorLevelLibrary.get_all_level_actors()
print("TOTAL ACTORS:", len(actors))

building_mats = {}
road_info = []
sidewalk_info = []
sun_actors = []

for a in actors:
    lbl = a.get_actor_label()
    cls = a.get_class().get_name()
    if any(k in lbl.lower() for k in ["sun", "sky", "daynight", "time", "directional", "snowtrack"]):
        sun_actors.append((lbl, cls))
    if isinstance(a, unreal.StaticMeshActor):
        smc = a.static_mesh_component
        sm = smc.static_mesh if smc else None
        sm_name = sm.get_name() if sm else "None"
        if any(k in sm_name for k in ["Gebaeude", "Landmark", "Schlossschule", "Netto", "Kirche", "Haus"]):
            mats = []
            for i in range(smc.get_num_materials()):
                m = smc.get_material(i)
                slot_name = str(sm.static_materials[i].material_slot_name) if sm and i < len(sm.static_materials) else str(i)
                mats.append((i, slot_name, m.get_path_name() if m else "None"))
            building_mats[lbl] = {"mesh": sm.get_path_name() if sm else "None", "mats": mats}
        elif any(k in sm_name for k in ["Fahrbahn", "Strassen", "Buergersteig", "Bordstein"]):
            mats = []
            for i in range(smc.get_num_materials()):
                m = smc.get_material(i)
                slot_name = str(sm.static_materials[i].material_slot_name) if sm and i < len(sm.static_materials) else str(i)
                mats.append((i, slot_name, m.get_path_name() if m else "None"))
            b = a.get_actor_bounds(False)
            info = {"label": lbl, "mesh": sm.get_path_name() if sm else "None", "mats": mats, "origin": (round(b[0].x,1), round(b[0].y,1), round(b[0].z,1)), "extent": (round(b[1].x,1), round(b[1].y,1), round(b[1].z,1))}
            if "Fahrbahn" in sm_name:
                road_info.append(info)
            else:
                sidewalk_info.append(info)

print("SUN/SKY/SNOW ACTORS:", sun_actors[:20])
print("ROADS:", json.dumps(road_info, indent=2))
print("SIDEWALKS/CURBS:", json.dumps(sidewalk_info, indent=2))
print("BUILDING ACTORS COUNT:", len(building_mats))
unique_b_mats = {}
for lbl, data in building_mats.items():
    for idx, slot, mpath in data["mats"]:
        key = (slot, mpath)
        unique_b_mats[key] = unique_b_mats.get(key, 0) + 1
print("UNIQUE BUILDING SLOTS/MATS:")
for (slot, mpath), cnt in sorted(unique_b_mats.items(), key=lambda x: -x[1]):
    print(f"  [{cnt:3d}x] slot={slot} | mat={mpath}")


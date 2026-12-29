
import unreal, json

ea = unreal.EditorActorSubsystem()
el = unreal.EditorAssetLibrary
actors = ea.get_all_level_actors()

print("TOTAL_ACTORS:", len(actors))

bordstein_actors = []
landscape_actors = []
snow_actors = []
roof_mats = set()
road_mats = set()
sidewalk_mats = set()
curb_mats = {}
building_sample = []

for a in actors:
    name = a.get_name()
    label = a.get_actor_label()
    cls = a.get_class().get_name()
    low = (name + " " + label + " " + cls).lower()

    if "landscape" in low:
        landscape_actors.append((name, label, cls))
    if "snow" in low or "schnee" in low:
        snow_actors.append((name, label, cls))

    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    for c in comps:
        sm = c.static_mesh
        sm_name = sm.get_name() if sm else ""
        sm_path = sm.get_path_name() if sm else ""
        sm_low = (sm_name + " " + sm_path + " " + label).lower()

        if "bordstein" in sm_low or "curb" in sm_low or "kante" in sm_low or "kerb" in sm_low:
            mats = [c.get_material(i).get_path_name() if c.get_material(i) else "None" for i in range(c.get_num_materials())]
            bordstein_actors.append({
                "actor": label, "class": cls, "comp": c.get_class().get_name(),
                "mesh": sm_path, "mats": mats,
                "loc": [round(a.get_actor_location().x,1), round(a.get_actor_location().y,1), round(a.get_actor_location().z,1)],
                "inst": c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else 1
            })
            for m in mats:
                curb_mats[m] = curb_mats.get(m, 0) + 1

        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            if not m: continue
            mp = m.get_path_name()
            mpl = mp.lower()
            if "dach" in mpl or "roof" in mpl or "ziegel" in mpl or "schiefer" in mpl:
                roof_mats.add(mp)
            if "strass" in mpl or "road" in mpl or "asphalt" in mpl or "fahrbahn" in mpl or "pflaster" in mpl:
                road_mats.add(mp)
            if "gehweg" in mpl or "sidewalk" in mpl or "buerger" in mpl or "bordstein" in mpl or "curb" in mpl:
                sidewalk_mats.add(mp)

print("LANDSCAPES:", landscape_actors)
print("SNOW_ACTORS:", snow_actors[:20])
print("BORDSTEIN_COUNT:", len(bordstein_actors))
print("BORDSTEIN_SAMPLE:", json.dumps(bordstein_actors[:10], indent=2))
print("CURB_MATS:", json.dumps(curb_mats, indent=2))
print("ROOF_MATS:", sorted(roof_mats))
print("ROAD_MATS:", sorted(road_mats))
print("SIDEWALK_MATS:", sorted(sidewalk_mats))

# Also list all assets in /Game/SektorC/Materials and /Game/SektorC/Strassen_v6 or similar
for folder in ["/Game/SektorC/Materials", "/Game/SektorC/05_Materialien_Masken_Winter", "/Game/SektorC/Strassen_v6", "/Game/SektorC/Gebaeude_v6"]:
    if el.does_directory_exist(folder):
        assets = el.list_assets(folder, recursive=True, include_folder=False)
        mats = [a for a in assets if "/M_" in a or "/MI_" in a or "Bord" in a or "Dach" in a or "Snow" in a or "Schnee" in a or "Curb" in a]
        print(f"FOLDER {folder}: total={len(assets)}, matching={len(mats)}")
        for x in sorted(mats)[:40]:
            print("  ", x)

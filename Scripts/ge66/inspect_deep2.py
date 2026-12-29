
import unreal, json

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
el = unreal.EditorAssetLibrary

def dump_mi(path):
    obj = unreal.load_asset(path)
    if not obj:
        return {"error": "not found"}
    info = {"class": obj.get_class().get_name(), "path": path}
    if isinstance(obj, unreal.MaterialInstance):
        parent = obj.get_editor_property("parent")
        info["parent"] = parent.get_path_name() if parent else None
        scalars = {}
        for p in obj.get_editor_property("scalar_parameter_values"):
            scalars[str(p.parameter_info.name)] = round(p.parameter_value, 4)
        vectors = {}
        for p in obj.get_editor_property("vector_parameter_values"):
            v = p.parameter_value
            vectors[str(p.parameter_info.name)] = [round(v.r,3), round(v.g,3), round(v.b,3), round(v.a,3)]
        textures = {}
        for p in obj.get_editor_property("texture_parameter_values"):
            textures[str(p.parameter_info.name)] = p.parameter_value.get_path_name() if p.parameter_value else None
        info["scalars"] = scalars
        info["vectors"] = vectors
        info["textures"] = textures
        if parent:
            info["all_scalar_names"] = [str(n) for n in mel.get_scalar_parameter_names(parent)]
            info["all_vector_names"] = [str(n) for n in mel.get_vector_parameter_names(parent)]
            info["all_texture_names"] = [str(n) for n in mel.get_texture_parameter_names(parent)]
    elif isinstance(obj, unreal.Material):
        info["all_scalar_names"] = [str(n) for n in mel.get_scalar_parameter_names(obj)]
        info["all_vector_names"] = [str(n) for n in mel.get_vector_parameter_names(obj)]
        info["all_texture_names"] = [str(n) for n in mel.get_texture_parameter_names(obj)]
        info["num_expressions"] = mel.get_num_material_expressions(obj)
    return info

actors = ea.get_all_level_actors()
curb_slots = []
sidewalk_slots = []
roof_slots = {}
all_roof_actors_sample = []

for a in actors:
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    for c in comps:
        sm = c.static_mesh
        sm_path = sm.get_path_name() if sm else ""
        slot_names = [str(s) for s in c.get_material_slot_names()]
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            if not m: continue
            mp = m.get_path_name()
            if "Bordstein" in mp:
                bmin, bmax = c.get_local_bounds()
                curb_slots.append({
                    "actor": a.get_actor_label(), "mesh": sm_path, "slot": i,
                    "slot_name": slot_names[i] if i < len(slot_names) else "",
                    "mat": mp,
                    "loc": [round(a.get_actor_location().x,1), round(a.get_actor_location().y,1), round(a.get_actor_location().z,1)],
                    "local_size": [round(bmax.x-bmin.x,1), round(bmax.y-bmin.y,1), round(bmax.z-bmin.z,1)]
                })
            if "Buergersteig" in mp:
                sidewalk_slots.append({"actor": a.get_actor_label(), "mesh": sm_path, "slot": i})
            if any(k in mp.lower() for k in ["dach", "roof", "ziegel", "schiefer", "flachdach"]):
                roof_slots[mp] = roof_slots.get(mp, 0) + 1
                if len(all_roof_actors_sample) < 10:
                    all_roof_actors_sample.append((a.get_actor_label(), sm_path, i, mp))

print("CURB_SLOTS_COUNT:", len(curb_slots))
print("CURB_SLOTS_SAMPLE:", json.dumps(curb_slots[:10], indent=2))
print("SIDEWALK_SLOTS_COUNT:", len(sidewalk_slots))
print("ROOF_SLOTS_COUNTS:", json.dumps(roof_slots, indent=2))

for p in [
    "/Game/SektorC/Map/Strassen_v6/Materials/MI_Strassen_v6_Bordstein_Granit",
    "/Game/SektorC/Map/Strassen_v6/Materials/MI_Strassen_v6_Buergersteig",
    "/Game/SektorC/Map/Strassen_v6/Materials/MI_Strassen_v6_Asphalt_Haupt",
    "/Game/SektorC/Map/Strassen_v6/Materials/MI_Strassen_v6_Parkweg",
    "/Game/SektorC/Map/Gebaeude_v6/Materials/MI_Geb6_Dach_Ziegel_Rot",
    "/Game/SektorC/Map/Gebaeude_v6/Materials/MI_Geb6_Dach_Schiefer",
    "/Game/SektorC/Map/Gebaeude_v6/Materials/MI_Geb6_Dach_Ziegel_Braun",
    "/Game/SektorC/Map/Gebaeude_v6/Materials/MI_Geb6_Dach_Flach_Bitumen",
    "/Game/SektorC/Map/Landmarks_Schlossberg/Materials/MI_Schule_Dach_Schiefer",
    "/Game/SektorC/Map/Landmarks_Schlossberg/Materials/MI_Netto_Flachdach",
]:
    print("MI_DUMP:", json.dumps(dump_mi(p)))

# Check textures in /Game/SektorC/Materials and /Game/SektorC/Map/Strassen_v6 and /Game/SektorC/Textures
for folder in ["/Game/SektorC/Materials", "/Game/SektorC/Map/Strassen_v6", "/Game/SektorC/Map/Gebaeude_v6", "/Game/SektorC/Textures"]:
    if el.does_directory_exist(folder):
        assets = el.list_assets(folder, recursive=True, include_folder=False)
        hits = [a for a in assets if any(k in a for k in ["MPC_", "Master", "M_Strassen", "M_Geb", "Snow", "Schnee", "Granit", "Bordstein", "T_"])]
        print(f"HITS {folder} ({len(hits)}):")
        for x in sorted(hits)[:35]:
            print("  ", x)

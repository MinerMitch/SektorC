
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
        # Also get all default scalar/vector/texture params from parent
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

# 1. Inspect Landscape
actors = ea.get_all_level_actors()
for a in actors:
    if a.get_class().get_name() == "Landscape":
        lm = a.get_editor_property("landscape_material")
        print("LANDSCAPE_MAT:", lm.get_path_name() if lm else None)
        if lm:
            print("LANDSCAPE_MI:", json.dumps(dump_mi(lm.get_path_name()), indent=2))
    if "SnowTrack" in a.get_class().get_name():
        print("SNOW_TRACK_ACTOR:", a.get_name(), a.get_actor_label())
        for prop in ["track_render_target", "snow_track_rt", "mpc", "parameter_collection", "track_area_size"]:
            try:
                print("  prop", prop, "=", a.get_editor_property(prop))
            except Exception:
                pass

# 2. Find all actors/components with Bordstein or Buergersteig or Roof materials
curb_slots = []
sidewalk_slots = []
roof_slots = {}
all_strassen_actors = []

for a in actors:
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    for c in comps:
        sm = c.static_mesh
        sm_path = sm.get_path_name() if sm else ""
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            if not m: continue
            mp = m.get_path_name()
            if "Bordstein" in mp:
                curb_slots.append({
                    "actor": a.get_actor_label(), "mesh": sm_path, "slot": i,
                    "slot_name": str(c.get_material_slot_names()[i]) if i < len(c.get_material_slot_names()) else "",
                    "mat": mp,
                    "loc": [round(a.get_actor_location().x,1), round(a.get_actor_location().y,1), round(a.get_actor_location().z,1)],
                    "bounds_extent": [round(c.bounds.box_extent.x,1), round(c.bounds.box_extent.y,1), round(c.bounds.box_extent.z,1)]
                })
            if "Buergersteig" in mp:
                sidewalk_slots.append({
                    "actor": a.get_actor_label(), "mesh": sm_path, "slot": i, "mat": mp
                })
            if any(k in mp.lower() for k in ["dach", "roof", "ziegel", "schiefer", "flachdach"]):
                roof_slots[mp] = roof_slots.get(mp, 0) + 1

print("CURB_SLOTS_COUNT:", len(curb_slots))
print("CURB_SLOTS_SAMPLE:", json.dumps(curb_slots[:15], indent=2))
print("SIDEWALK_SLOTS_COUNT:", len(sidewalk_slots))
print("ROOF_SLOTS_COUNTS:", json.dumps(roof_slots, indent=2))

# 3. Dump key MIs
for p in [
    "/Game/SektorC/Map/Strassen_v6/Materials/MI_Strassen_v6_Bordstein_Granit",
    "/Game/SektorC/Map/Strassen_v6/Materials/MI_Strassen_v6_Buergersteig",
    "/Game/SektorC/Map/Strassen_v6/Materials/MI_Strassen_v6_Asphalt_Haupt",
    "/Game/SektorC/Map/Strassen_v6/Materials/MI_Strassen_v6_Parkweg",
    "/Game/SektorC/Map/Gebaeude_v6/Materials/MI_Geb6_Dach_Ziegel_Rot",
    "/Game/SektorC/Map/Gebaeude_v6/Materials/MI_Geb6_Dach_Schiefer",
    "/Game/SektorC/Map/Gebaeude_v6/Materials/MI_Geb6_Dach_Flach_Bitumen",
    "/Game/SektorC/Map/Landmarks_Schlossberg/Materials/MI_Schule_Dach_Schiefer",
    "/Game/SektorC/Map/Landmarks_Schlossberg/Materials/MI_Netto_Flachdach",
]:
    print("MI_DUMP", p, ":", json.dumps(dump_mi(p)))

# 4. Check existing MPCs and Winter materials
for folder in ["/Game/SektorC/Materials", "/Game/SektorC/Map/Strassen_v6/Materials", "/Game/SektorC/Map/Gebaeude_v6/Materials"]:
    if el.does_directory_exist(folder):
        assets = el.list_assets(folder, recursive=True, include_folder=False)
        for a in sorted(assets):
            if any(k in a for k in ["MPC_", "Master", "Snow", "Schnee", "Landscape", "Strassen_v6", "Geb6", "Bordstein"]):
                print("ASSET:", a)

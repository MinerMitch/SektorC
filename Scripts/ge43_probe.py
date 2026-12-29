import unreal, json, os

val = unreal.SystemLibrary.get_console_variable_int_value("r.Nanite.AllowTessellation")
print("NANITE_ALLOW_TESSELLATION =", val)
print("HAS_PCG_GRAPH =", hasattr(unreal, "PCGGraph"))
print("HAS_PCG_VOLUME =", hasattr(unreal, "PCGVolume"))
print("HAS_PCG_COMPONENT =", hasattr(unreal, "PCGComponent"))

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = ues.get_editor_world()
print("CURRENT_WORLD =", w.get_name() if w else None)
if not w or w.get_name() != "L_Schlossberg":
    les.load_level("/Game/SektorC/Maps/L_Schlossberg")
    w = ues.get_editor_world()
    print("LOADED_WORLD =", w.get_name() if w else None)

# 1. Landscape info
actors = eas.get_all_level_actors()
print("TOTAL_ACTORS =", len(actors))
for a in actors:
    lbl = a.get_actor_label()
    if "Landscape" in lbl or isinstance(a, unreal.LandscapeProxy):
        origin, extent = a.get_actor_bounds(False)
        print(f"LANDSCAPE: {lbl} ({a.get_class().get_name()}) loc={a.get_actor_location()} origin={origin} extent={extent}")
        if hasattr(a, "landscape_material") and a.landscape_material:
            print("  landscape_material:", a.landscape_material.get_path_name())
        try:
            # Try getting target layers
            if hasattr(a, "get_landscape_actor"):
                la = a.get_landscape_actor()
            else:
                la = a
            # Check layer infos via AssetRegistry in /Game/SektorC
        except Exception as e:
            print("  layer err:", e)

# Search LandscapeLayerInfoObject assets
ar = unreal.AssetRegistryHelpers.get_asset_registry()
layer_assets = ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Landscape", "LandscapeLayerInfoObject"))
print("LANDSCAPE_LAYER_INFOS:")
for ad in layer_assets:
    obj = ad.get_asset()
    ln = obj.get_editor_property("layer_name") if obj else None
    print(f"  {ad.package_name} -> layer_name={ln}")

# Check water / road / vehicle actors around Salzstrasse 37
print("KEY_ACTORS:")
for a in actors:
    lbl = a.get_actor_label()
    if any(k in lbl for k in ["Auto", "Wasser", "Teich", "Water", "Strasse", "Road", "Salz", "PlayerStart"]):
        origin, extent = a.get_actor_bounds(False)
        print(f"  {lbl} ({a.get_class().get_name()}) folder={a.get_folder_path()} loc={a.get_actor_location()} bounds_z=[{origin.z-extent.z:.1f}, {origin.z+extent.z:.1f}]")

# 2. Sommer Foliage meshes
sommer_assets = unreal.EditorAssetLibrary.list_assets("/Game/SektorC/Foliage/Sommer", recursive=True, include_folder=False)
print(f"\nSOMMER_FOLIAGE_COUNT = {len(sommer_assets)}")
sommer_info = []
for p in sorted(sommer_assets):
    obj = unreal.EditorAssetLibrary.load_asset(p)
    if not isinstance(obj, unreal.StaticMesh):
        continue
    b = obj.get_bounding_box()
    size = b.max - b.min
    mats = obj.get_editor_property("static_materials")
    mat_list = []
    for i, sm in enumerate(mats):
        mi = sm.material_interface
        mat_list.append({
            "slot": i,
            "slot_name": str(sm.material_slot_name),
            "mat_path": mi.get_path_name() if mi else None
        })
    num_tris = obj.get_num_triangles(0) if hasattr(obj, "get_num_triangles") else -1
    bs = obj.get_editor_property("body_setup")
    caps = []
    boxes = []
    spheres = []
    if bs:
        ag = bs.get_editor_property("agg_geom")
        for c in ag.get_editor_property("sphyl_elems"):
            caps.append({"center": [c.center.x, c.center.y, c.center.z], "r": c.radius, "len": c.length})
        for bx in ag.get_editor_property("box_elems"):
            boxes.append({"center": [bx.center.x, bx.center.y, bx.center.z], "x": bx.x, "y": bx.y, "z": bx.z})
        for sp in ag.get_editor_property("sphere_elems"):
            spheres.append({"center": [sp.center.x, sp.center.y, sp.center.z], "r": sp.radius})
    nanite = obj.get_editor_property("nanite_settings")
    info = {
        "path": p,
        "name": obj.get_name(),
        "tris": num_tris,
        "min": [round(b.min.x,1), round(b.min.y,1), round(b.min.z,1)],
        "max": [round(b.max.x,1), round(b.max.y,1), round(b.max.z,1)],
        "size": [round(size.x,1), round(size.y,1), round(size.z,1)],
        "nanite": bool(nanite.enabled) if nanite else False,
        "materials": mat_list,
        "capsules": caps,
        "boxes": boxes,
        "spheres": spheres,
    }
    sommer_info.append(info)
    print(f"  {info['name']}: tris={num_tris}, size={info['size']}, minZ={info['min'][2]}, maxZ={info['max'][2]}, nanite={info['nanite']}, caps={len(caps)}")
    for m in mat_list:
        print(f"    slot[{m['slot']}] ({m['slot_name']}): {m['mat_path']}")

with open(r"D:\SektorC\Scripts\ge43_sommer_info.json", "w", encoding="utf-8") as f:
    json.dump(sommer_info, f, indent=2)

# 3. Check PCG classes available
pcg_classes = sorted([n for n in dir(unreal) if n.startswith("PCG") and ("Settings" in n or "Graph" in n or "Volume" in n or "Component" in n or "Spawner" in n or "Filter" in n or "Noise" in n or "Transform" in n or "Sampler" in n or "Landscape" in n or "Projection" in n or "Difference" in n or "Bounds" in n)])
print(f"\nPCG_CLASSES ({len(pcg_classes)}):", ", ".join(pcg_classes[:60]))

# 4. Stone / gravel materials for Kiesel
all_mats = unreal.EditorAssetLibrary.list_assets("/Game/SektorC", recursive=True, include_folder=False)
stone_mats = [p for p in all_mats if any(k in p.lower() for k in ["kies", "schotter", "stein", "sockel", "gravel", "rock", "stone"]) and ("MI_" in p or "M_" in p)]
print("\nSTONE_MATERIALS:", stone_mats[:15])

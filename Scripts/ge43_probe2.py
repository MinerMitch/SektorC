import unreal, json

# Check Nanite cvars
for cv in ["r.Nanite.AllowTessellation", "r.Nanite.Tessellation", "r.Nanite.MaxPixelsPerEdge", "r.Nanite"]:
    v = unreal.SystemLibrary.get_console_variable_int_value(cv)
    print(f"CVAR {cv} = {v}")

# 2. Sommer Foliage StaticMeshes
sommer_assets = unreal.EditorAssetLibrary.list_assets("/Game/SektorC/Foliage/Sommer", recursive=True, include_folder=False)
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
    if bs:
        ag = bs.get_editor_property("agg_geom")
        for c in ag.get_editor_property("sphyl_elems"):
            ctr = c.get_editor_property("center")
            caps.append({"center": [round(ctr.x,1), round(ctr.y,1), round(ctr.z,1)], "r": round(c.get_editor_property("radius"),1), "len": round(c.get_editor_property("length"),1)})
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
    }
    sommer_info.append(info)
    print(f"  {info['name']}: tris={num_tris}, size={info['size']}, minZ={info['min'][2]}, maxZ={info['max'][2]}, nanite={info['nanite']}, caps={caps}")
    for m in mat_list:
        print(f"    slot[{m['slot']}] ({m['slot_name']}): {m['mat_path']}")

print(f"TOTAL_SOMMER_SM = {len(sommer_info)}")
with open(r"D:\SektorC\Scripts\ge43_sommer_info.json", "w", encoding="utf-8") as f:
    json.dump(sommer_info, f, indent=2)

# Check PCG classes
pcg_classes = sorted([n for n in dir(unreal) if n.startswith("PCG") and any(k in n for k in ["Settings", "Graph", "Volume", "Component", "Spawner", "Filter", "Noise", "Transform", "Sampler", "Landscape", "Projection", "Difference", "Bounds", "MeshEntry", "Selector", "Weighted"])])
print(f"\nPCG_CLASSES ({len(pcg_classes)}):")
for c in pcg_classes:
    if any(k in c for k in ["Landscape", "SurfaceSampler", "Density", "Transform", "StaticMesh", "Filter", "Projection", "Difference", "GetActor", "WorldRay", "Bounds", "PointFilter", "AttributeFilter", "Volume"]):
        print(" ", c)

# Stone materials
all_mats = unreal.EditorAssetLibrary.list_assets("/Game/SektorC", recursive=True, include_folder=False)
stone_mats = [p for p in all_mats if any(k in p.lower() for k in ["kies", "schotter", "stein", "sockel", "gravel", "rock", "stone"]) and ("MI_" in p or "M_" in p)]
print("\nSTONE_MATERIALS:", stone_mats[:15])

import unreal, json

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    les.editor_request_end_play()
    print("ENDED_PIE")

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = eas.get_all_level_actors()

water_keywords = ['water', 'wasser', 'teich', 'see', 'lake', 'fluss', 'river', 'chemnitz', 'pleisse', 'bach', 'stream', 'pond', 'ocean', 'schlossteich']
water_actors = []
for a in actors:
    name = a.get_name()
    label = a.get_actor_label()
    cls = a.get_class().get_name()
    low = (name + ' ' + label + ' ' + cls).lower()
    is_water = any(k in low for k in water_keywords)
    # Also check static mesh / materials
    mats = []
    mesh_name = ""
    smc = a.get_component_by_class(unreal.StaticMeshComponent)
    if smc:
        sm = smc.static_mesh
        if sm:
            mesh_name = sm.get_path_name()
            if any(k in mesh_name.lower() for k in water_keywords):
                is_water = True
        for i in range(smc.get_num_materials()):
            m = smc.get_material(i)
            mp = m.get_path_name() if m else "None"
            mats.append(mp)
            if any(k in mp.lower() for k in water_keywords):
                is_water = True
    if is_water:
        loc = a.get_actor_location()
        scale = a.get_actor_scale3d()
        origin, extent = a.get_actor_bounds(False)
        water_actors.append({
            "name": name,
            "label": label,
            "class": cls,
            "loc": [round(loc.x,1), round(loc.y,1), round(loc.z,1)],
            "scale": [round(scale.x,2), round(scale.y,2), round(scale.z,2)],
            "bounds_origin": [round(origin.x,1), round(origin.y,1), round(origin.z,1)],
            "bounds_extent": [round(extent.x,1), round(extent.y,1), round(extent.z,1)],
            "mesh": mesh_name,
            "mats": mats
        })

print("TOTAL_ACTORS:", len(actors))
print("WATER_ACTORS_COUNT:", len(water_actors))
for wa in water_actors[:60]:
    print(json.dumps(wa, ensure_ascii=False))

# Check existing water assets in Content
ar = unreal.AssetRegistryHelpers.get_asset_registry()
assets = ar.get_assets_by_path('/Game', recursive=True)
water_assets = []
for ad in assets:
    p = str(ad.package_name)
    if any(k in p.lower() for k in ['water', 'wasser', 'teich', 'fluss', 'river', 'lake', 'pond']):
        water_assets.append(f"{ad.asset_class_path.asset_name}: {p}")
print("EXISTING_WATER_ASSETS_COUNT:", len(water_assets))
for a in water_assets[:40]:
    print("  ASSET:", a)

import unreal

ar = unreal.AssetRegistryHelpers.get_asset_registry()
for root in ['/Game/WaterMaterials', '/Game/WaterPlane']:
    assets = ar.get_assets_by_path(root, recursive=True)
    print(f"=== {root} ({len(assets)} assets) ===")
    for ad in sorted(assets, key=lambda x: str(x.package_name)):
        cls = str(ad.asset_class_path.asset_name)
        pkg = str(ad.package_name)
        if cls in ('Material', 'MaterialInstanceConstant', 'StaticMesh', 'Blueprint'):
            extra = ""
            if cls in ('Material', 'MaterialInstanceConstant'):
                m = unreal.load_asset(pkg)
                if m:
                    base = m.get_base_material() if hasattr(m, 'get_base_material') else m
                    bm = str(base.get_editor_property('blend_mode')) if base else "?"
                    ts = base.get_editor_property('two_sided') if base else "?"
                    extra = f" | blend={bm} two_sided={ts}"
                    if cls == 'MaterialInstanceConstant':
                        p = m.get_editor_property('parent')
                        extra += f" parent={p.get_name() if p else None}"
            print(f"  [{cls}] {pkg}{extra}")

print("=== CURRENT WATER MATERIALS ===")
for p in ['/Game/SektorC/Materials/Sommer_v1/M_Wasser_Sommer_v1', '/Game/SektorC/Materials/Environment/M_Water_SektorC', '/Game/SektorC/Materials/Environment/MI_Water_SektorC']:
    m = unreal.load_asset(p)
    if m:
        base = m.get_base_material() if hasattr(m, 'get_base_material') else m
        print(f"  {p} -> class={m.get_class().get_name()} blend={base.get_editor_property('blend_mode')} two_sided={base.get_editor_property('two_sided')}")

print("=== KEY LANDMARKS / BRIDGES / WATER Z ===")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    low = lbl.lower()
    if any(k in low for k in ['bruecke', 'bridge', 'schlossteich', 'promenade', 'watervolume', 'playerstart', 'fluss', 'chemnitz_fluss']):
        if any(skip in low for skip in ['schild', 'lamp', 'building', 'tree', 'cam_', 'sidewalk', 'gelaender', 'infotafel']):
            continue
        loc = a.get_actor_location()
        ori, ext = a.get_actor_bounds(False)
        print(f"  {lbl} ({a.get_class().get_name()}) loc=({loc.x:.0f},{loc.y:.0f},{loc.z:.0f}) bounds_ori=({ori.x:.0f},{ori.y:.0f},{ori.z:.0f}) ext=({ext.x:.0f},{ext.y:.0f},{ext.z:.0f})")

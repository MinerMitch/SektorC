import unreal
# mapping context contents
for p in ["/Game/VehicleTemplate/Input/IMC_Vehicle_Default", "/Game/Input/IMC_Default"]:
    if not unreal.EditorAssetLibrary.does_asset_exist(p):
        print("NO", p); continue
    imc = unreal.EditorAssetLibrary.load_asset(p)
    try:
        maps = imc.get_editor_property("mappings")
    except Exception as e:
        maps = None
        print("map err", e)
        try:
            dkm = imc.get_editor_property("default_key_mappings")
            maps = dkm.get_editor_property("mappings")
        except Exception as e2:
            print("dkm err", e2)
    acts = []
    if maps:
        for mp in maps:
            try:
                a = mp.get_editor_property("action")
                k = mp.get_editor_property("key")
                acts.append((a.get_name() if a else None, str(k)))
            except Exception as e:
                acts.append(str(e))
    print("IMC", p, acts)

# input assets
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for ad in ar.get_assets_by_path("/Game", recursive=True):
    n = str(ad.asset_name)
    if n.startswith("IA_VH") or n.startswith("IMC_") or "CitySample" in str(ad.package_name) and "Input" in str(ad.package_name):
        print("IN", str(ad.asset_class_path.asset_name), str(ad.package_name))

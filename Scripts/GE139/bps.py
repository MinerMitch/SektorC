import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
assets = ar.get_assets_by_path("/Game", recursive=True)
n = 0
for ad in assets:
    cls = str(ad.asset_class_path.asset_name)
    name = str(ad.asset_name)
    pkg = str(ad.package_name)
    low = (name + " " + pkg).lower()
    if cls in ("Blueprint", "BlueprintGeneratedClass") and any(k in low for k in ["vehicle","car","auto","offroad","patrol","sport","pawn","bike","truck","motorrad","fahrzeug","kart"]):
        parent = ""
        try:
            parent = str(ad.get_tag_value("ParentClass"))
        except Exception as e:
            parent = "err"
        native = ""
        try:
            native = str(ad.get_tag_value("NativeParentClass"))
        except Exception:
            pass
        print("BP|%s|%s|parent=%s|native=%s" % (cls, pkg, parent, native))
        n += 1
print("COUNT", n)
# also any asset whose native parent is wheeled
print("--- all BP with Wheeled/Vehicle parent ---")
for ad in assets:
    cls = str(ad.asset_class_path.asset_name)
    if cls not in ("Blueprint",): continue
    tags = []
    for t in ("ParentClass","NativeParentClass"):
        try:
            tags.append(str(ad.get_tag_value(t)))
        except Exception:
            tags.append("")
    joined = " ".join(tags)
    if any(k in joined for k in ["WheeledVehicle","VehiclePawn","ChaosVehicle"]):
        print("VEHBP|%s|parent=%s|native=%s" % (str(ad.package_name), tags[0], tags[1]))

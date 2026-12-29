import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    assets = ar.get_assets_by_path("/Game/Megaplant_Library", recursive=True)
    for a in assets:
        p = str(a.package_name)
        if "/Instances/" in p and not p.split("/")[-1].startswith(("Branch_Norway_Spruce_01","Twig")):
            continue
        P(str(a.asset_class_path.asset_name), p)
    for path in ["/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A",
                 "/Game/Megaplant_Library/Tree_Norway_Spruce/Instances/Branch_Norway_Spruce_01"]:
        obj = unreal.load_asset(path)
        P("LOAD", path, type(obj).__name__ if obj else None)
        if isinstance(obj, unreal.StaticMesh):
            b = obj.get_bounding_box()
            P("  bounds", b.min, b.max)
            P("  mats", [ (str(m.material_slot_name), m.material_interface.get_path_name() if m.material_interface else None) for m in obj.static_materials])
            bs = obj.get_editor_property("body_setup")
            P("  body", bs)
        elif isinstance(obj, unreal.SkeletalMesh):
            b = obj.get_bounds()
            P("  bounds origin", b.origin, "extent", b.box_extent)
            P("  mats", [ (str(m.material_slot_name), m.material_interface.get_path_name() if m.material_interface else None) for m in obj.materials])
            P("  nanite", obj.get_editor_property("nanite_settings").get_editor_property("enabled") if True else None)
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\spruce_inspect.txt","w",encoding="utf-8").write("\n".join(OUT))

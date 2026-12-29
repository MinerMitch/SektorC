import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    ar.scan_paths_synchronous(["/Game/SektorC/FabFoliage_GE137"], True)
    p = "/Game/SektorC/FabFoliage_GE137/SM_GE137_CommonHazel_Forest_04"
    P("exists", unreal.EditorAssetLibrary.does_asset_exist(p))
    sm = unreal.load_asset(p)
    P("loaded", sm.get_path_name() if sm else None, sm.get_name() if sm else None)
    if sm:
        b = sm.get_bounding_box()
        P("bounds", round(b.max.z-b.min.z), round(b.max.x-b.min.x), round(b.max.y-b.min.y))
        P("mats", [(str(m.material_slot_name), m.material_interface.get_path_name() if m.material_interface else None) for m in sm.static_materials])
        agg = sm.get_editor_property("body_setup").get_editor_property("agg_geom")
        P("convex", len(list(agg.get_editor_property("convex_elems"))))
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\copytest.txt","w",encoding="utf-8").write("\n".join(OUT))


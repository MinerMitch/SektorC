import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
mel = unreal.MaterialEditingLibrary
def info(path):
    a = unreal.load_asset(path)
    if not a:
        P("MISSING", path); return
    P("==", path, a.get_class().get_name())
    if isinstance(a, unreal.StaticMesh):
        b = a.get_bounding_box()
        P(" bounds", round(b.min.x,1), round(b.min.y,1), round(b.min.z,1), "->", round(b.max.x,1), round(b.max.y,1), round(b.max.z,1))
        P(" tris", a.get_num_triangles(0), "lods", a.get_num_lods())
        P(" mats", [(str(m.material_slot_name), m.material_interface.get_path_name() if m.material_interface else None) for m in a.static_materials])
        try:
            bs = a.get_editor_property("body_setup")
            agg = bs.get_editor_property("agg_geom") if bs else None
            if agg:
                P(" collision", "sphyl", len(agg.get_editor_property("sphyl_elems")), "box", len(agg.get_editor_property("box_elems")), "convex", len(agg.get_editor_property("convex_elems")), "sphere", len(agg.get_editor_property("sphere_elems")))
            P(" collision trace", bs.get_editor_property("collision_trace_flag") if bs else None)
        except Exception as e:
            P(" coll err", e)
    if isinstance(a, unreal.MaterialInstanceConstant):
        parent = a.get_editor_property("parent")
        P(" parent", parent.get_path_name() if parent else None)
        base = parent
        names = []
        try:
            names = [str(n) for n in mel.get_scalar_parameter_names(a)]
        except Exception as e:
            P(" names err", e)
        for n in names:
            if any(k in n.lower() for k in ["wind", "anim"]):
                try:
                    v = mel.get_material_instance_scalar_parameter_value(a, n)
                except Exception as e:
                    v = str(e)
                P("  scalar", n, v)
        try:
            for n in [str(x) for x in mel.get_static_switch_parameter_names(a)]:
                if "wind" in n.lower():
                    P("  switch", n, mel.get_material_instance_static_switch_parameter_value(a, n))
        except Exception as e:
            P(" sw err", e)
for p in [
 "/Game/SektorC/FabFoliage_GE135/SM_GE135_Strauch_Alder_Sapling_04",
 "/Game/SektorC/FabFoliage_GE135/SM_GE135_Strauch_Alder_Sapling_06",
 "/Game/CommonHazel/Geometry/SimpleWind/SM_CommonHazel_Sapling_01",
 "/Game/CommonHazel/Geometry/SimpleWind/SM_CommonHazel_Forest_03",
 "/Game/CommonHazel/Geometry/SimpleWind/SM_CommonHazel_Forest_04",
 "/Game/CommonHazel/Geometry/SimpleWind/SM_CommonHazel_Field_02",
 "/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A",
 "/Game/SektorC/Foliage/GTA_Nature/SM_GTA_Tree_Pine",
]:
    info(p)
# list hazel geometry folders
ar = unreal.AssetRegistryHelpers.get_asset_registry()
assets = ar.get_assets_by_path("/Game/CommonHazel", True)
mats = sorted(set(str(x.package_name) for x in assets if str(x.asset_class_path.asset_name) in ("MaterialInstanceConstant","Material")))
for m in mats:
    P("HAZELMAT", m)
open(r"D:\SektorC\Scripts\ge137\inspect2.txt","w",encoding="utf-8").write("\n".join(OUT))

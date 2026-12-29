import unreal, gc
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
mel = unreal.MaterialEditingLibrary
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
def coll(sm):
    bs = sm.get_editor_property("body_setup")
    if not bs: return "nobody"
    agg = bs.get_editor_property("agg_geom")
    sph = list(agg.get_editor_property("sphyl_elems"))
    d = dict(sphyl=len(sph), box=len(list(agg.get_editor_property("box_elems"))), convex=len(list(agg.get_editor_property("convex_elems"))), sphere=len(list(agg.get_editor_property("sphere_elems"))))
    if sph:
        d["sph0"] = sph[0].export_text()
    try:
        d["trace"] = str(bs.get_editor_property("collision_trace_flag"))
    except Exception as e:
        pass
    return d
base = "/Game/SektorC/FabFoliage_GE137/"
for n in ["MI_GE137_Hazel_TwoSided", "MI_GE137_Hazel_Tileable", "MI_GE137_Spruce_Bark", "MI_GE137_Spruce_Foliage", "MI_GE137_Spruce_Decorations"]:
    mi = unreal.load_asset(base + n)
    vals = {}
    for p in ["Wind Animation Strength", "Wind Noise Strength", "Additional Wind Animation Noise Strength"]:
        try:
            vals[p] = round(mel.get_material_instance_scalar_parameter_value(mi, p), 3)
        except Exception as e:
            vals[p] = "err"
    P("MI", n, "parent", mi.get_editor_property("parent").get_path_name(), vals)
for n in ["SM_GE137_NorwaySpruce_A","SM_GE137_NorwaySpruce_B","SM_GE137_NorwaySpruce_C","SM_GE137_NorwaySpruce_D","SM_GE137_CommonHazel_Forest_03"]:
    sm = unreal.load_asset(base + n)
    b = sm.get_bounding_box()
    ns = sm.get_editor_property("nanite_settings").export_text()
    P("SM", n, "bounds", [round(v) for v in (b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)], "nanite", sm.get_editor_property("nanite_settings").get_editor_property("enabled"), "parts", ns.count("MeshObjectPath="))
    P("  mats", [(str(m.material_slot_name), m.material_interface.get_path_name() if m.material_interface else None) for m in sm.static_materials])
    P("  coll", coll(sm))
    try:
        P("  tris lod0", sm.get_num_triangles(0), "lods", sm.get_num_lods())
    except Exception as e:
        P("  tri err", e)
for n in ["Forest_04", "Sapling_02", "Sapling_03"]:
    P("exists GE137", n, unreal.EditorAssetLibrary.does_asset_exist(base + "SM_GE137_CommonHazel_" + n))
unreal.SystemLibrary.collect_garbage()
P("DONE")
open(r"D:\SektorC\Scripts\ge137\final_inspect.txt","w",encoding="utf-8").write("\n".join(OUT))


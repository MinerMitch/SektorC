import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    if not unreal.EditorAssetLibrary.does_directory_exist("/Game/SektorC/FabFoliage_GE137"):
        unreal.EditorAssetLibrary.make_directory("/Game/SektorC/FabFoliage_GE137")
    src = "/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A"
    sk = unreal.load_asset(src)
    dm = unreal.DynamicMesh()
    opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod = unreal.GeometryScriptMeshReadLOD()
    dm, outcome = unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(sk, dm, opts, lod)
    P("copy", outcome, "tris", dm.get_triangle_count())
    # material ids
    try:
        P("has materials", dm.get_has_material_i_ds() if hasattr(dm, "get_has_material_i_ds") else "?")
    except Exception as e:
        P("matid err", e)
    dst = "/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A"
    copts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    copts.set_editor_property("enable_nanite", True)
    ns = copts.get_editor_property("nanite_settings")
    ns.set_editor_property("enabled", True)
    copts.set_editor_property("nanite_settings", ns)
    copts.set_editor_property("enable_collision", False)
    sm, outcome2 = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, dst, copts)
    P("create", outcome2, sm.get_path_name() if sm else None)
    if sm:
        b = sm.get_bounding_box()
        P("bounds", b.min, b.max)
        P("slots", [(str(m.material_slot_name), m.material_interface.get_path_name() if m.material_interface else None) for m in sm.static_materials])
        P("tris", sm.get_num_triangles(0))
        P("sections", sm.get_num_sections(0))
        P("nanite", sm.get_editor_property("nanite_settings").get_editor_property("enabled"))
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\conv1.txt","w",encoding="utf-8").write("\n".join(OUT))

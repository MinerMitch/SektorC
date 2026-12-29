import unreal, json, time, traceback
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
    open(r"D:\SektorC\Scripts\ge137\bake_cmd.txt","w",encoding="utf-8").write("\n".join(OUT))
try:
    t0 = time.time()
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    P("WORLD", w.get_path_name() if w else None)
    data = json.load(open(r"D:\SektorC\Scripts\ge137\asm_A.json"))
    parts = data["parts"]
    nodes = data["nodes"]
    opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod = unreal.GeometryScriptMeshReadLOD()
    lod.set_editor_property("lod_type", unreal.GeometryScriptLODType.RENDER_DATA)
    sk = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A")
    target = unreal.DynamicMesh()
    target, oc = unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(sk, target, opts, lod)
    mats, slots = unreal.GeometryScript_AssetUtils.get_material_list_from_skeletal_mesh(sk)
    target_mats = list(mats)
    P("trunk tris", target.get_triangle_count())
    by_part = {}
    for n in nodes:
        by_part.setdefault(n[0], []).append(n)
    ident = unreal.Transform()
    for pi, plist in sorted(by_part.items()):
        sm_path = parts[pi].split(".")[0].replace("/SKM_", "/")
        sm = unreal.load_asset(sm_path)
        dm = unreal.DynamicMesh()
        dm, oc2 = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, opts, lod)
        secres = unreal.GeometryScript_AssetUtils.get_section_material_list_from_static_mesh(sm, lod)
        pmats = list(secres[0])
        transforms = []
        for n in plist:
            q = unreal.Quat(n[1], n[2], n[3], n[4])
            tr = unreal.Transform(location=unreal.Vector(n[5], n[6], n[7]), rotation=q.rotator(), scale=unreal.Vector(n[8], n[9], n[10]))
            transforms.append(tr)
        target, target_mats = unreal.GeometryScript_MeshEdits.append_mesh_transformed_with_materials(target, target_mats, dm, pmats, transforms, ident, True, True)
        P("part", pi, sm.get_name(), len(transforms), "total", target.get_triangle_count())
    P("simplify start", target.get_triangle_count())
    sopts = unreal.GeometryScriptSimplifyMeshOptions()
    unreal.GeometryScript_MeshSimplification.apply_simplify_to_triangle_count(target, 350000, sopts)
    P("simplified", target.get_triangle_count())
    dst = "/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A"
    if unreal.EditorAssetLibrary.does_asset_exist(dst):
        unreal.EditorAssetLibrary.delete_asset(dst)
    copts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    copts.set_editor_property("enable_nanite", True)
    ns = copts.get_editor_property("nanite_settings")
    ns.set_editor_property("enabled", True)
    copts.set_editor_property("nanite_settings", ns)
    copts.set_editor_property("enable_collision", False)
    smnew, oc3 = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(target, dst, copts)
    P("create", oc3)
    if smnew:
        for i, m in enumerate(target_mats):
            if m:
                smnew.set_material(i, m)
        P("slots", [(str(m.material_slot_name), m.material_interface.get_name() if m.material_interface else None) for m in smnew.static_materials])
        b = smnew.get_bounding_box()
        P("bounds", b.min, b.max)
        unreal.EditorAssetLibrary.save_loaded_asset(smnew, False)
        P("saved")
    P("seconds", round(time.time()-t0, 1))
except Exception:
    P(traceback.format_exc())

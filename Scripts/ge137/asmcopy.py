import unreal, re
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
def flush():
    open(r"D:\SektorC\Scripts\ge137\asmcopy.txt","w",encoding="utf-8").write("\n".join(OUT))
try:
    dst = "/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A"
    if not unreal.EditorAssetLibrary.does_asset_exist(dst):
        src = "/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A"
        sk = unreal.load_asset(src)
        dm = unreal.DynamicMesh()
        opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
        lod = unreal.GeometryScriptMeshReadLOD()
        dm, outcome = unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(sk, dm, opts, lod)
        P("copy trunk", outcome, "tris", dm.get_triangle_count())
        copts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        copts.set_editor_property("enable_nanite", True)
        ns = copts.get_editor_property("nanite_settings")
        ns.set_editor_property("enabled", True)
        copts.set_editor_property("nanite_settings", ns)
        copts.set_editor_property("enable_collision", False)
        sm, oc2 = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, dst, copts)
        P("create", oc2, sm.get_path_name() if sm else None)
    sm = unreal.load_asset(dst)
    mats = [
        unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Bark_01"),
        unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Foliage_01"),
        unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Decorations_01"),
    ]
    for i, m in enumerate(mats):
        sm.set_material(i, m)
    P("slots", [(str(m.material_slot_name), m.material_interface.get_name() if m.material_interface else None) for m in sm.static_materials])
    sk = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A")
    txt = sk.get_editor_property("nanite_settings").export_text()
    i = txt.find("NaniteAssemblyData=")
    asm = txt[i:]
    P("asm len", len(asm))
    P("asm head", asm[:300])
    # remap skeletal parts to static branch meshes
    def repl(m):
        p = m.group(1)
        q = p.replace("/SKM_", "/")
        return 'MeshObjectPath="%s"' % q
    asm2 = re.sub(r'MeshObjectPath="([^"]+)"', repl, asm)
    paths = re.findall(r'MeshObjectPath="([^"]+)"', asm2)
    missing = [p for p in paths if not unreal.EditorAssetLibrary.does_asset_exist(p.split(".")[0])]
    P("parts", len(paths), "missing", missing)
    ns = sm.get_editor_property("nanite_settings")
    P("static ns before", ns.export_text()[-200:])
    try:
        ns.import_text(asm2)
        P("import ok")
    except Exception as e:
        P("import err", e)
    sm.set_editor_property("nanite_settings", ns)
    after = sm.get_editor_property("nanite_settings").export_text()
    P("after has assembly", "NaniteAssemblyData=" in after, "parts", len(re.findall(r'MeshObjectPath=', after)), "nodes", len(re.findall(r'PartIndex=', after)))
    P("after tail", after[-250:])
    flush()
except Exception:
    import traceback
    P(traceback.format_exc())
    flush()

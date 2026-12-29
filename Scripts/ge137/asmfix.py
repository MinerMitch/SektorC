import unreal, re
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
def flush():
    open(r"D:\SektorC\Scripts\ge137\asmfix.txt","w",encoding="utf-8").write("\n".join(OUT))
try:
    dst = "/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A"
    sm = unreal.load_asset(dst)
    sk = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A")
    txt = sk.get_editor_property("nanite_settings").export_text()
    def repl(m):
        p = m.group(1)
        pkg, obj = p.split(".")
        pkg2 = pkg.replace("/SKM_", "/")
        obj2 = obj[4:] if obj.startswith("SKM_") else obj
        return 'MeshObjectPath="%s.%s"' % (pkg2, obj2)
    txt2 = re.sub(r'MeshObjectPath="([^"]+)"', repl, txt)
    paths = re.findall(r'MeshObjectPath="([^"]+)"', txt2)
    bad = []
    for p in paths:
        a = unreal.load_asset(p)
        if not a or a.get_class().get_name() != "StaticMesh":
            bad.append(p)
    P("parts", len(paths), "bad", bad)
    ns = sm.get_editor_property("nanite_settings")
    ns.import_text(txt2)
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    sms.set_nanite_settings(sm, ns, True)
    after = sm.get_editor_property("nanite_settings").export_text()
    P("after paths", re.findall(r'MeshObjectPath="([^"]+)"', after)[:2], "nodes", len(re.findall("PartIndex=", after)))
    P("save", unreal.EditorAssetLibrary.save_loaded_asset(sm, False))
    tags = unreal.EditorAssetLibrary.get_tag_values(dst)
    P("NaniteTriangles", tags.get("NaniteTriangles"), "ApproxSize", tags.get("ApproxSize"))
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor = eas.spawn_actor_from_object(sm, unreal.Vector(0, 0, 50000), unreal.Rotator(0, 0, 0))
    P("actor bounds", actor.get_actor_bounds(False))
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(2600, -2600, 51500), unreal.Rotator(0, 0, 135))
    cc = cap.capture_component2d
    cc.texture_target = rt
    cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
    cc.fov_angle = 45.0
    cc.capture_scene()
    cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Scripts/ge137/shots", "preview_spruce_assembly2.png")
    eas.destroy_actor(cap)
    eas.destroy_actor(actor)
    P("done")
except Exception:
    import traceback
    P(traceback.format_exc())
flush()

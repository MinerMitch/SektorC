import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
def flush():
    open(r"D:\SektorC\Scripts\ge137\asm_on2.txt","w",encoding="utf-8").write("\n".join(OUT))
try:
    P("FOLIAGE", unreal.SystemLibrary.get_console_variable_int_value("r.Nanite.Foliage"))
    P("ASM", unreal.SystemLibrary.get_console_variable_int_value("r.Nanite.AllowAssemblies"))
    dst = "/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A"
    sm = unreal.load_asset(dst)
    import re
    txt = sm.get_editor_property("nanite_settings").export_text()
    P("parts", len(re.findall("MeshObjectPath=", txt)), "nodes", len(re.findall("PartIndex=", txt)))
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    ns = sms.get_nanite_settings(sm)
    sms.set_nanite_settings(sm, ns, True)
    P("save", unreal.EditorAssetLibrary.save_loaded_asset(sm, False))
    tags = unreal.EditorAssetLibrary.get_tag_values(dst)
    P("NaniteTriangles", tags.get("NaniteTriangles"), "ApproxSize", tags.get("ApproxSize"))
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    actor = eas.spawn_actor_from_object(sm, unreal.Vector(0, 0, 50000), unreal.Rotator(0, 0, 0))
    P("bounds", actor.get_actor_bounds(False))
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(2600, -2600, 51500), unreal.Rotator(0, 0, 135))
    cc = cap.capture_component2d
    cc.texture_target = rt
    cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
    cc.fov_angle = 45.0
    cc.capture_scene()
    cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Scripts/ge137/shots", "preview_spruce_assembly4.png")
    eas.destroy_actor(cap)
    eas.destroy_actor(actor)
    sk = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A")
    a2 = eas.spawn_actor_from_object(sk, unreal.Vector(0, 0, 50000), unreal.Rotator(0, 0, 0))
    cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(2600, -2600, 51500), unreal.Rotator(0, 0, 135))
    cc = cap.capture_component2d
    cc.texture_target = rt
    cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
    cc.fov_angle = 45.0
    cc.capture_scene()
    cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Scripts/ge137/shots", "preview_skel_A2.png")
    eas.destroy_actor(cap)
    eas.destroy_actor(a2)
    P("done")
except Exception:
    import traceback
    P(traceback.format_exc())
flush()

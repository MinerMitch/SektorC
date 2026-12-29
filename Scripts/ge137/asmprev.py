import unreal, os
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
def flush():
    open(r"D:\SektorC\Scripts\ge137\asmprev.txt","w",encoding="utf-8").write("\n".join(OUT))
try:
    p = "/Game/Megaplant_Library/Tree_Norway_Spruce/Instances/Branch_Norway_Spruce_Top_01.SKM_Branch_Norway_Spruce_Top_01"
    a = unreal.load_asset(p)
    P("load weird", a.get_path_name() if a else None, a.get_class().get_name() if a else None)
    b = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Instances/Branch_Norway_Spruce_Top_01")
    P("load normal", b.get_path_name() if b else None, b.get_class().get_name() if b else None)
    dst = "/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A"
    sm = unreal.load_asset(dst)
    P("save", unreal.EditorAssetLibrary.save_loaded_asset(sm, False))
    tags = unreal.EditorAssetLibrary.get_tag_values(dst)
    for k in ["NaniteEnabled","NaniteTriangles","Triangles","Vertices","ApproxSize"]:
        P(k, tags.get(k) if hasattr(tags, "get") else None)
    P("bounds", sm.get_bounding_box().min, sm.get_bounding_box().max)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor = eas.spawn_actor_from_object(sm, unreal.Vector(0, 0, 50000), unreal.Rotator(0, 0, 0))
    actor.set_actor_label("GE137_Preview_Spruce_A")
    P("actor bounds", actor.get_actor_bounds(False))
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(2200, -2200, 51400), unreal.Rotator(0, -2, 135))
    cc = cap.capture_component2d
    cc.texture_target = rt
    cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
    cc.fov_angle = 50.0
    cc.capture_scene()
    cc.capture_scene()
    out_dir = "D:/SektorC/Scripts/ge137/shots"
    unreal.RenderingLibrary.export_render_target(w, rt, out_dir, "preview_spruce_assembly.png")
    P("exported")
    eas.destroy_actor(cap)
    eas.destroy_actor(actor)
    P("cleaned")
except Exception:
    import traceback
    P(traceback.format_exc())
flush()

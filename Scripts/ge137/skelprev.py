import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    sk = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A")
    actor = eas.spawn_actor_from_object(sk, unreal.Vector(0, 0, 50000), unreal.Rotator(0, 0, 0))
    P("skel actor", actor.get_class().get_name() if actor else None, actor.get_actor_bounds(False) if actor else None)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(2600, -2600, 51500), unreal.Rotator(0, 0, 135))
    cc = cap.capture_component2d
    cc.texture_target = rt
    cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
    cc.fov_angle = 45.0
    cc.capture_scene()
    cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Scripts/ge137/shots", "preview_skel_A.png")
    eas.destroy_actor(cap)
    if actor:
        eas.destroy_actor(actor)
    sm = unreal.load_asset("/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A")
    tags = unreal.EditorAssetLibrary.get_tag_values("/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A")
    P("NaniteTriangles", tags.get("NaniteTriangles"), "NaniteEnabled", tags.get("NaniteEnabled"))
    P("done")
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\skelprev.txt","w",encoding="utf-8").write("\n".join(OUT))

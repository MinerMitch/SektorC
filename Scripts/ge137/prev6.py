import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for a in list(eas.get_all_level_actors()):
        if "GE137_Preview" in a.get_actor_label():
            eas.destroy_actor(a)
            P("removed old preview")
    sm = unreal.load_asset("/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A")
    actor = eas.spawn_actor_from_object(sm, unreal.Vector(0, 0, 50000), unreal.Rotator(0, 0, 0))
    actor.set_actor_label("GE137_Preview_Spruce_A")
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(2800, -2800, 51600), unreal.Rotator(0, 2, 135))
    cc = cap.capture_component2d
    cc.texture_target = rt
    cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
    cc.fov_angle = 42.0
    cc.capture_scene()
    cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Scripts/ge137/shots", "preview_spruce_assembly6.png")
    eas.destroy_actor(cap)
    eas.destroy_actor(actor)
    P("done")
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\prev6.txt","w",encoding="utf-8").write("\n".join(OUT))

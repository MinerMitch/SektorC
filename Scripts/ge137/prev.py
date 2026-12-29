import unreal, os
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    sm = unreal.load_asset("/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A")
    mats = [
        unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Bark_01"),
        unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Foliage_01"),
        unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Decorations_01"),
    ]
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for i, m in enumerate(mats):
        sm.set_material(i, m)
    P("slots", [(str(m.material_slot_name), m.material_interface.get_path_name() if m.material_interface else None) for m in sm.static_materials])
    P("lod0 tris", sm.get_num_triangles(0), "verts", sm.get_num_vertices(0), "lods", sm.get_num_lods())
    try:
        nan = sm.get_editor_property("nanite_settings")
        P("nanite", nan.get_editor_property("enabled"))
    except Exception as e:
        P(e)
    # section info
    for s in range(sm.get_num_sections(0)):
        try:
            P("section", s, "matidx", sms.get_lod_material_slot(sm, 0, s) if hasattr(sms, "get_lod_material_slot") else "?")
        except Exception as e:
            P("section err", e)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    # find an existing pine instance location to preview nearby? place preview far above origin temporarily
    actor = eas.spawn_actor_from_object(sm, unreal.Vector(0, 0, 50000), unreal.Rotator(0, 0, 0))
    actor.set_actor_label("GE137_Preview_Spruce_A")
    P("spawned", actor.get_actor_location())
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(1800, -1800, 51200), unreal.Rotator(0, -5, 135))
    cc = cap.capture_component2d
    cc.texture_target = rt
    cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
    cc.fov_angle = 50.0
    cc.capture_scene()
    cc.capture_scene()
    out_dir = "D:/SektorC/Scripts/ge137/shots"
    os.makedirs(out_dir, exist_ok=True)
    unreal.RenderingLibrary.export_render_target(w, rt, out_dir, "preview_spruce_A.png")
    P("exported")
    eas.destroy_actor(cap)
    eas.destroy_actor(actor)
    P("cleaned preview")
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\prev.txt","w",encoding="utf-8").write("\n".join(OUT))

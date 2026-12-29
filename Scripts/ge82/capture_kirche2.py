
import unreal, os

act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

shot_dir = r"D:\SektorC\Screenshots\ge82"
os.makedirs(shot_dir, exist_ok=True)

def capture_shot(filename, cam_loc, look_at, fov=62.0):
    rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cap = act_sub.spawn_actor_from_class(unreal.SceneCapture2D, cam_loc)
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, look_at)
    cap.set_actor_rotation(rot, False)
    comp = cap.capture_component2d
    comp.texture_target = rt
    comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
    comp.fov_angle = fov
    # Set stable daytime exposure for single-frame SceneCapture2D (matches PPV_Noir_SektorC daytime viewport)
    pps = comp.post_process_settings
    pps.set_editor_property("override_auto_exposure_method", True)
    pps.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    pps.set_editor_property("override_auto_exposure_bias", True)
    pps.set_editor_property("auto_exposure_bias", 1.8)
    comp.post_process_settings = pps
    comp.post_process_blend_weight = 1.0
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, shot_dir, filename)
    act_sub.destroy_actor(cap)
    p = os.path.join(shot_dir, filename)
    print(f"Captured {p} ({os.path.getsize(p)//1024 if os.path.exists(p) else 0} KB)")

# 1) Close-up of Schloßkirche tower + buttresses from park side (-Y looking +Y)
capture_shot(
    "01_kirche_turm_nah.png",
    unreal.Vector(11600.0, -27400.0, 2750.0),
    unreal.Vector(12200.0, -23180.0, 3450.0),
    fov=62.0,
)

# 2) Wider view of Schloßkirche tower + nave + adjacent Gründerzeit building
capture_shot(
    "02_kirche_turm_gesamt.png",
    unreal.Vector(11800.0, -30200.0, 2950.0),
    unreal.Vector(13400.0, -23180.0, 3400.0),
    fov=66.0,
)

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dm = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"DIRTY CHECK: content={len(dc)}, maps={len(dm)}")

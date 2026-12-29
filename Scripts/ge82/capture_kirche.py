
import unreal, os

act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

# Grab PPV_Noir_SektorC settings so SceneCapture2D exposure matches viewport
ppv_settings = None
for a in act_sub.get_all_level_actors():
    if "PPV_Noir" in a.get_actor_label():
        ppv_settings = a.get_editor_property("settings")
        print("Using PPV:", a.get_actor_label())
        break

shot_dir = r"D:\SektorC\Screenshots\ge82"
os.makedirs(shot_dir, exist_ok=True)

def capture_shot(filename, cam_loc, look_at, fov=60.0):
    rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cap = act_sub.spawn_actor_from_class(unreal.SceneCapture2D, cam_loc)
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, look_at)
    cap.set_actor_rotation(rot, False)
    comp = cap.capture_component2d
    comp.texture_target = rt
    comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
    comp.fov_angle = fov
    if ppv_settings is not None:
        comp.post_process_settings = ppv_settings
        comp.post_process_blend_weight = 1.0
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, shot_dir, filename)
    act_sub.destroy_actor(cap)
    p = os.path.join(shot_dir, filename)
    print(f"Captured {p} ({os.path.getsize(p)//1024 if os.path.exists(p) else 0} KB)")

# 1) Close-up of Schloßkirche tower + buttresses (matching 02_photoreal_facades_closeup angle)
capture_shot(
    "01_kirche_turm_nah.png",
    unreal.Vector(14800.0, -20300.0, 2750.0),
    unreal.Vector(11450.0, -23180.0, 3450.0),
    fov=58.0,
)

# 2) Wider view of Schloßkirche tower + nave + adjacent building (matching 01_daylight_schlossberg_street angle)
capture_shot(
    "02_kirche_turm_gesamt.png",
    unreal.Vector(17200.0, -18600.0, 2950.0),
    unreal.Vector(12200.0, -23200.0, 3400.0),
    fov=64.0,
)

dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dm = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"DIRTY CHECK: content={len(dc)}, maps={len(dm)}")

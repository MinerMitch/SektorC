
import unreal, os

act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

ppv_settings = None
for a in act_sub.get_all_level_actors():
    if "PPV_Noir" in a.get_actor_label():
        ppv_settings = a.get_editor_property("settings")
        break

shot_dir = r"D:\SektorC\Screenshots\ge82"
os.makedirs(shot_dir, exist_ok=True)

rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cam_loc = unreal.Vector(10300.0, -25900.0, 4550.0)
look_at = unreal.Vector(11450.0, -23180.0, 3850.0)
cap = act_sub.spawn_actor_from_class(unreal.SceneCapture2D, cam_loc)
cap.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(cam_loc, look_at), False)
comp = cap.capture_component2d
comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
comp.fov_angle = 54.0
if ppv_settings is not None:
    comp.post_process_settings = ppv_settings
    comp.post_process_settings.set_editor_property("override_auto_exposure_bias", True)
    comp.post_process_settings.set_editor_property("auto_exposure_bias", 1.15)
    comp.post_process_blend_weight = 1.0
comp.capture_scene()
unreal.RenderingLibrary.export_render_target(world, rt, shot_dir, "01_kirche_turm_nah.png")
act_sub.destroy_actor(cap)

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dm = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"DIRTY CHECK: content={len(dc)}, maps={len(dm)}")

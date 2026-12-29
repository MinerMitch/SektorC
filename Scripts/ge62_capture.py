
import unreal, os, time

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
RL = unreal.RenderingLibrary

os.makedirs(r"D:\SektorC\Screenshots", exist_ok=True)
world = UES.get_editor_world()

def capture_shot(cam_loc, tgt_loc, out_dir, out_name):
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, tgt_loc)
    UES.set_level_viewport_camera_info(cam_loc, rot)
    LES.editor_set_viewport_realtime(True)
    LES.editor_invalidate_viewports()

    # Spawn temporary SceneCapture2D for 100% deterministic capture (works even when editor is unfocused)
    rt = RL.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    cap_actor = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SceneCapture2D, cam_loc, rot)
    comp = cap_actor.capture_component2d
    comp.set_editor_property("texture_target", rt)
    comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
    comp.set_editor_property("capture_every_frame", False)
    comp.set_editor_property("capture_on_movement", False)
    comp.set_editor_property("fov_angle", 68.0)
    comp.capture_scene()
    RL.export_render_target(world, rt, out_dir, out_name)
    cap_actor.destroy_actor()
    print(f"CAPTURED: {os.path.join(out_dir, out_name)}")

# Shot 1: Close-up of Fichte (-20305, 32574, 607) + Deciduous (-19355, 31874, 572)
capture_shot(
    unreal.Vector(-18550.0, 33650.0, 1200.0),
    unreal.Vector(-19830.0, 32224.0, 1100.0),
    r"D:\SektorC\Screenshots",
    "ge62_uhd_winter_closeup.png"
)

# Shot 2: Street & park overview in L_Schlossberg
capture_shot(
    unreal.Vector(-16950.0, -8120.0, 2260.0),
    unreal.Vector(-16046.0, -7234.0, 2000.0),
    r"D:\SektorC\Screenshots",
    "ge62_uhd_winter_overview.png"
)

# Restore original camera
UES.set_level_viewport_camera_info(
    unreal.Vector(-9869.47, -20376.20, 1851.48),
    unreal.Rotator(0.0, -130.36, 0.0)
)
LES.editor_invalidate_viewports()
dirty = len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()) + len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
print("DIRTY_AFTER_SHOTS:", dirty)


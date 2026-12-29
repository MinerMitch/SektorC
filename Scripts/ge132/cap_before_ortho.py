import unreal, os

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = ues.get_editor_world()
rl = unreal.RenderingLibrary

for a in eas.get_all_level_actors():
    if isinstance(a, unreal.SceneCapture2D) and a.get_actor_location().z > 90000:
        eas.destroy_actor(a)

out_dir = "C:/Users/heini/ge132_stage"
os.makedirs(out_dir, exist_ok=True)

views = [
    ("before_kreuz.png",    -504700.0, -104750.0, 160000.0),
    ("before_mitte.png",    -319800.0, -189500.0, 120000.0),
    ("before_corridor.png", -290000.0, -135000.0, 560000.0),
]

rt = rl.create_render_target2d(w, 1600, 1600, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 150000), unreal.Rotator(0, -90, -90))
cc = cap.capture_component2d
cc.texture_target = rt
cc.projection_type = unreal.CameraProjectionMode.ORTHOGRAPHIC
cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame = False
cc.capture_on_movement = False
cc.show_flag_settings = [unreal.EngineShowFlagsSetting("Fog", False)]

for fname, cx, cy, ortho_w in views:
    cap.set_actor_location(unreal.Vector(cx, cy, 120000.0), False, False)
    cap.set_actor_rotation(unreal.Rotator(0.0, -90.0, -90.0), False)
    cc.ortho_width = ortho_w
    cc.capture_scene()
    rl.export_render_target(w, rt, out_dir, fname)
    print("EXPORTED:", fname)

eas.destroy_actor(cap)
print("FILES:", os.listdir(out_dir))

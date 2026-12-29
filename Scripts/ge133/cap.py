import unreal, os
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = ues.get_editor_world()
rl = unreal.RenderingLibrary
out_dir = "C:/Users/heini/ge133_stage"
views = [
    ("ortho_kreuz.png",    -504700.0, -104750.0, 180000.0),
    ("ortho_mitte.png",    -319800.0, -189500.0, 140000.0),
    ("ortho_corridor.png", -300000.0, -120000.0, 600000.0),
    ("ortho_salz.png",     -16500.0,  -6500.0,   60000.0),
    ("ortho_a4west.png",   -650000.0,  0.0,      300000.0),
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
for fname, cx, cy, ow in views:
    cap.set_actor_location(unreal.Vector(cx, cy, 150000.0), False, False)
    cap.set_actor_rotation(unreal.Rotator(0.0, -90.0, -90.0), False)
    cc.ortho_width = ow
    cc.capture_scene()
    cc.capture_scene()
    rl.export_render_target(w, rt, out_dir, fname)
    print("EXPORTED", fname, cx, cy, ow)
eas.destroy_actor(cap)

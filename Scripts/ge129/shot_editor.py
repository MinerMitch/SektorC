import unreal, math, os
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
print("pie", les.is_in_play_in_editor())
w = ues.get_editor_world()
out_dir = "D:/SektorC/Screenshots/ge129"
os.makedirs(out_dir, exist_ok=True)
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
def look(src, dst):
    dx, dy, dz = dst.x-src.x, dst.y-src.y, dst.z-src.z
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d
comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.capture_every_frame = False
comp.capture_on_movement = False
comp.fov_angle = 75.0
shots = [
  ("editor_start_overview", unreal.Vector(-16650.0, -7650.0, 2250.0), unreal.Vector(-13800.0, -7600.0, 1900.0)),
  ("editor_start_top", unreal.Vector(-14500.0, -7600.0, 3800.0), unreal.Vector(-14490.0, -7600.0, 1900.0)),
]
for name, loc, tgt in shots:
    cap.set_actor_location_and_rotation(loc, look(loc, tgt), False, True)
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, out_dir, name + ".png")
eas.destroy_actor(cap)
print("ok")

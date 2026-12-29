import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
out_dir = "D:/SektorC/Screenshots/ge129"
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
comp.fov_angle = 90.0
loc = unreal.Vector(-16559.0, -7215.0, 2160.0)
cap.set_actor_location_and_rotation(loc, look(loc, unreal.Vector(-13500.0, -7300.0, 1900.0)), False, True)
comp.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, out_dir, "editor_ps_to_cars.png")
# top wider
cap.set_actor_location_and_rotation(unreal.Vector(-15500.0, -7000.0, 9000.0), unreal.Rotator(0.0, -89.0, -40.0), False, True)
comp.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, out_dir, "editor_start_topwide.png")
eas.destroy_actor(cap)
print("ok")

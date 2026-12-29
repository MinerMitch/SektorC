
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
out_dir = "D:/SektorC/Screenshots/ge129"
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d
comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.capture_every_frame = False
comp.capture_on_movement = False
comp.fov_angle = 60.0
def look(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
shots = [
  ("top_cars_start", (-19000, -4200, 14000), (-19000, -4201, 2000)),
  ("obl_cars_start", (-16500, -6500, 2600), (-19500, -3200, 2100)),
  ("top_leipziger_1063_1130", (-72000, -33500, 16000), (-72000, -33501, 3500)),
  ("top_buried_2212", (-158000, -90500, 18000), (-158000, -90501, 4900)),
  ("top_cw_3200", (-220000, -112000, 25000), (-220000, -112001, 5300)),
  ("top_cw_3800", (-245000, -130000, 30000), (-245000, -130001, 4900)),
  ("top_cw_end", (-305000, -168000, 40000), (-305000, -168001, 2900)),
]
for name, loc, tgt in shots:
    cap.set_actor_location_and_rotation(unreal.Vector(*loc), look(loc, tgt), False, True)
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, out_dir, name + ".png")
eas.destroy_actor(cap)
print("ok")

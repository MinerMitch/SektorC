
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
out_dir = "D:/SektorC/Screenshots/ge129"
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d; comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.fov_angle = 60.0
cap.set_actor_location_and_rotation(unreal.Vector(-79800,-37900,3880+3500), unreal.Rotator(0,-90,0), False, True)
comp.capture_scene(); unreal.RenderingLibrary.export_render_target(w, rt, out_dir, "info_top_after.png")
def look(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
src=(-79485+0.769*2500,-38354+0.639*2500,3880+300)
cap.set_actor_location_and_rotation(unreal.Vector(*src), look(src,(-79800,-38000,3800)), False, True)
comp.fov_angle=75
comp.capture_scene(); unreal.RenderingLibrary.export_render_target(w, rt, out_dir, "info_eye_after.png")
eas.destroy_actor(cap)

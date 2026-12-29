
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
def look(src, dst_):
    dx, dy, dz = dst_.x-src.x, dst_.y-src.y, dst_.z-src.z
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc = cap.capture_component2d
cc.texture_target = rt
cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame = False
cc.capture_on_movement = False
cc.fov_angle = 60.0
views = [
 ("mid_03_jct_close_west", unreal.Vector(-153000, -89500, 6500), unreal.Vector(-148500, -87200, 4950)),
 ("mid_04_jct_close_east", unreal.Vector(-140500, -84500, 6800), unreal.Vector(-145500, -86500, 5000)),
 ("mid_05_jct_top", unreal.Vector(-147000, -86800, 16000), unreal.Vector(-146990, -86800, 5000)),
 ("mid_06_viewport_right_close", unreal.Vector(-158500, -91500, 5600), unreal.Vector(-153000, -88000, 4900)),
]
for name, l, t in views:
    cap.set_actor_location_and_rotation(l, look(l, t), False, True)
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130", name + ".png")
eas.destroy_actor(cap)
print("ok")

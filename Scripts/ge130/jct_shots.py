
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
def look(src, dst):
    dx, dy, dz = dst.x-src.x, dst.y-src.y, dst.z-src.z
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
c = cap.capture_component2d
c.texture_target = rt
c.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
c.capture_every_frame = False
c.capture_on_movement = False
c.fov_angle = 75.0
J = unreal.Vector(-146500, -86800, 5000)
views = [
 ("before_02_kreuzung_wittgensdorfer", unreal.Vector(-146500-9000, -86800-5000, 5000+3500), J),
 ("before_02b_kreuzung_top", unreal.Vector(-146500, -86800, 5000+14000), unreal.Vector(-146490, -86800, 5000)),
 ("before_02c_kreuzung_north", unreal.Vector(-146500+6000, -86800+7000, 5000+3000), J),
]
for k, labs in {"base": [], "noribbon": ["GE118_LeipzigerStr_Asphalt_Ribbon"], "nocro": ["CRO_NWO_Roads_Overlay"]}.items():
    for l in labs: acts[l].set_is_temporarily_hidden_in_editor(True)
    for name, loc, tgt in views:
        if k != "base" and name != "before_02_kreuzung_wittgensdorfer": continue
        cap.set_actor_location_and_rotation(loc, look(loc, tgt), False, True)
        c.capture_scene(); c.capture_scene()
        unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130", (name if k=="base" else "diagj_" + k) + ".png")
    for l in labs: acts[l].set_is_temporarily_hidden_in_editor(False)
eas.destroy_actor(cap)
print("ok")

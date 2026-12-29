import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
allA=eas.get_all_level_actors()
print("actors", len(allA))
hid=[a.get_actor_label() for a in allA if a.is_hidden_ed()]
print("hidden_ed", len(hid), hid[:40])
invis=[]
for a in allA:
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        if not c.is_visible():
            invis.append(a.get_actor_label()+"/"+c.get_name())
print("invisible comps", len(invis), invis[:40])
# actors near current viewport cam
cam=unreal.Vector(-16903.4,-7011.0,2049.5)
near=[]
for a in allA:
    l=a.get_actor_location()
    d=math.hypot(l.x-cam.x,l.y-cam.y)
    if d<6000: near.append((round(d), a.get_actor_label(), a.get_class().get_name(), round(l.z)))
near.sort()
print("near cam", near[:40])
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
def shot(name, l, r, fov):
    cc.fov_angle = fov
    cap.set_actor_location_and_rotation(l, r, False, True)
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130", name + ".png")
shot("f_viewport", unreal.Vector(-159766.3, -88672.6, 6686.36), unreal.Rotator(0.0, -26.4, -14.97), 90.0)
J = unreal.Vector(-146500, -86800, 5000)
l = unreal.Vector(-146500-9000, -86800-5000, 8500)
shot("f_kreuzung", l, look(l, J), 75.0)
shot("f_top_jct", unreal.Vector(-146500, -86800, 14000), unreal.Rotator(0.0,-90.0,-15.0), 70.0)
shot("f_top_vp", unreal.Vector(-156000, -88500, 22000), unreal.Rotator(0.0,-90.0,-15.0), 70.0)
eas.destroy_actor(cap)
print("ok")

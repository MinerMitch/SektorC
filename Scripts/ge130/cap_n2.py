import unreal, math, json, os
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
os.makedirs("D:/SektorC/Screenshots/ge130/n2", exist_ok=True)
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
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130/n2", name + ".png")
shot("vp", unreal.Vector(-159766.3, -88672.6, 6686.36), unreal.Rotator(0.0, -26.4, -14.97), 90.0)
J = unreal.Vector(-146500, -86800, 5000)
l = unreal.Vector(-146500-9000, -86800-5000, 8500)
shot("jct", l, look(l, J), 75.0)
shot("jct_top", unreal.Vector(-146500, -86800, 14000), unreal.Rotator(0.0,-90.0,-15.0), 70.0)
line = json.load(open(r"D:\SektorC\Scripts\ge130\ribbon_line.json"))
for i in range(len(line)-1):
    a=line[i]; b=line[i+1]
    src=unreal.Vector(a[0],a[1],a[2]+2500)
    dst=unreal.Vector(b[0],b[1],b[2])
    shot("r_%02d"%i, src, look(src,dst), 75.0)
eas.destroy_actor(cap)
print("ok")



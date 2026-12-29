import unreal, math, json
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
line=json.load(open("D:/SektorC/Scripts/ge130/ribbon_line.json"))
# densify every ~25m
pts=[]
for i in range(len(line)-1):
    a=line[i]; b=line[i+1]
    d=math.hypot(b[0]-a[0], b[1]-a[1])
    n=max(1,int(d/2500))
    for k in range(n):
        t=k/n
        pts.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t))
pts.append(tuple(line[-1]))
rt=unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d
cc.texture_target=rt
cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False
cc.capture_on_movement=False
cc.fov_angle=80.0
for i,p in enumerate(pts):
    q=pts[min(i+1,len(pts)-1)]
    if i==len(pts)-1: q=p; p0=pts[i-1]; yaw=math.degrees(math.atan2(p[1]-p0[1], p[0]-p0[0]))
    else: yaw=math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))
    cap.set_actor_location_and_rotation(unreal.Vector(p[0],p[1],p[2]+220), unreal.Rotator(roll=0.0, pitch=-6.0, yaw=yaw), False, True)
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge131/route", "d_%02d.png"%i)
    print(i, round(p[0]), round(p[1]), round(p[2]), round(yaw))
eas.destroy_actor(cap)
print("ok", len(pts))

import unreal, math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rt=unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d
cc.texture_target=rt
cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False
cc.capture_on_movement=False
cc.fov_angle=90.0
yaw=174.82
fx,fy=math.cos(math.radians(yaw)),math.sin(math.radians(yaw))
vx,vy,vz=-185163.0,-98066.0,5319.0
for back,up,name in [(700,350,'a'),(650,300,'b'),(800,400,'c')]:
    cap.set_actor_location_and_rotation(unreal.Vector(vx-fx*back, vy-fy*back, vz+up), unreal.Rotator(roll=0.0, pitch=-8.0, yaw=yaw), False, True)
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge131b", "s05rep_"+name+".png")
eas.destroy_actor(cap)
print('ok')


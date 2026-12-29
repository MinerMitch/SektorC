import unreal, math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rt=unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d
cc.texture_target=rt
cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False
cc.capture_on_movement=False
cc.fov_angle=50.0
tx,ty,tz=-123300.0,-83000.0,6100.0
for k,(dx,dy) in enumerate([(-3000,2500),(3000,2500),(-3000,-2500),(3000,-2500),(0,4000),(0,-4000)]):
    x,y=tx+dx,ty+dy
    yaw=math.degrees(math.atan2(ty-y, tx-x))
    pitch=math.degrees(math.atan2(tz-5600, math.hypot(dx,dy)))
    cap.set_actor_location_and_rotation(unreal.Vector(x,y,5600.0), unreal.Rotator(roll=0.0, pitch=pitch+8, yaw=yaw), False, True)
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge131b", "fin_%d.png"%k)
eas.destroy_actor(cap)
print('ok')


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
cc.fov_angle=90.0
for idx,(x,y,z,yaw) in {33:(-142297,-83670,5253,-151.7), 32:(-140011,-82438,5307,-151.7), 34:(-144583,-84901,5199,-151.7)}.items():
    for dyaw in (0, 180):
        cap.set_actor_location_and_rotation(unreal.Vector(x,y,z+250), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw+dyaw), False, True)
        cc.capture_scene(); cc.capture_scene()
        unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge131b", "k_%d_%d.png"%(idx,dyaw))
eas.destroy_actor(cap)
print('ok')


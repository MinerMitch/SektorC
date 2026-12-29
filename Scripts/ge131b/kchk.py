import unreal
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
cap.set_actor_location_and_rotation(unreal.Vector(-140011,-82438,5307+250), unreal.Rotator(roll=0.0, pitch=0.0, yaw=-151.7), False, True)
cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge131b", "kchk.png")
eas.destroy_actor(cap)
print('ok')


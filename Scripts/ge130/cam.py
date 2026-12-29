import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = ues.get_editor_world()
loc, rot = ues.get_level_viewport_camera_info()
print("cam", loc, rot)
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, loc, rot)
c = cap.capture_component2d
c.texture_target = rt
c.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
c.capture_every_frame = False
c.capture_on_movement = False
c.fov_angle = 90.0
c.capture_scene(); c.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130", "cur_cam.png")
eas.destroy_actor(cap)
print("ok")

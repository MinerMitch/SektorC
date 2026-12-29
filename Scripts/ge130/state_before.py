import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
print("world", w.get_name(), "pie", les.is_in_play_in_editor())
print("dirty maps", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print("dirty content", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
loc, rot = ues.get_level_viewport_camera_info()
print("cam", loc, rot)
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, loc, rot)
c = cap.capture_component2d
c.texture_target = rt
c.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
c.capture_every_frame = False
c.capture_on_movement = False
c.fov_angle = 90.0
c.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130", "before_01_viewport.png")
eas.destroy_actor(cap)
print("ok")

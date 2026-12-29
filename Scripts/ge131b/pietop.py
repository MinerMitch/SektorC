import unreal
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_game_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(-15200,-6950,12000), unreal.Rotator(roll=0.0,pitch=-90.0,yaw=0.0))
print('cap', cap, cap.get_world().get_name() if cap else None)
rt=unreal.RenderingLibrary.create_render_target2d(w, 1200, 1200, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cc=cap.capture_component2d
cc.texture_target=rt
cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False
cc.capture_on_movement=False
cc.projection_type=unreal.CameraProjectionMode.ORTHOGRAPHIC
cc.ortho_width=4500.0
cc.capture_scene(); cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131b_stage", "pie_top.png")
cap.set_actor_location_and_rotation(unreal.Vector(-15600, -7700, 2150), unreal.Rotator(roll=0.0, pitch=-5.0, yaw=35.0), False, True)
cc.projection_type=unreal.CameraProjectionMode.PERSPECTIVE
cc.capture_scene(); cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131b_stage", "pie_side.png")
eas.destroy_actor(cap)

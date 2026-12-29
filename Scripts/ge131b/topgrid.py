import unreal
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rt=unreal.RenderingLibrary.create_render_target2d(w, 1200, 1200, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d
cc.texture_target=rt
cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False
cc.capture_on_movement=False
cc.projection_type=unreal.CameraProjectionMode.ORTHOGRAPHIC
cc.ortho_width=16000.0
cap.set_actor_location_and_rotation(unreal.Vector(-17600, -6200, 14000), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0), False, True)
cc.capture_scene(); cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131b_stage", "top_grid.png")
eas.destroy_actor(cap)
for gx in range(-21500,-12499,1000):
    a=eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(gx,-6200,6000), unreal.Rotator(0,0,0))
    c=a.static_mesh_component
    c.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'))
    a.set_actor_scale3d(unreal.Vector(0.3,160.0,0.3))
    a.set_actor_label('TMPGRID_X_%d'%gx)
for gy in range(-10000,-1999,1000):
    a=eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(-17000,gy,6000), unreal.Rotator(0,0,0))
    c=a.static_mesh_component
    c.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'))
    a.set_actor_scale3d(unreal.Vector(90.0,0.3,0.3))
    a.set_actor_label('TMPGRID_Y_%d'%gy)
cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131b_stage", "top_grid2.png")
n=0
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith('TMPGRID_'):
        eas.destroy_actor(a); n+=1
print('removed', n)

import unreal, math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        if c.static_mesh and 'Bruecke' in c.static_mesh.get_name():
            for i in range(c.get_instance_count()):
                t=c.get_instance_transform(i, True)
                if math.hypot(t.translation.x+167696, t.translation.y+97859)<200:
                    b=c.static_mesh.get_bounds()
                    print(a.get_actor_label(), c.static_mesh.get_name(), i, t.translation, t.rotation.rotator(), t.scale3d, "bounds", b.origin, b.box_extent, "coll", c.get_collision_enabled())
rt=unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(-168228+1500,-96320+900,4780+900), unreal.Rotator(roll=0.0, pitch=-25.0, yaw=math.degrees(math.atan2(-900,-1500))))
cc=cap.capture_component2d; cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False
cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge131/props", "p44.png")
cap.set_actor_location_and_rotation(unreal.Vector(-176420+1800,-97928,4904+1500), unreal.Rotator(roll=0.0, pitch=-35.0, yaw=180.0), False, True)
cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge131/props", "p47.png")
eas.destroy_actor(cap)

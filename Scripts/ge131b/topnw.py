import unreal
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rt=unreal.RenderingLibrary.create_render_target2d(w, 1600, 1600, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d
cc.texture_target=rt
cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False
cc.capture_on_movement=False
cc.projection_type=unreal.CameraProjectionMode.ORTHOGRAPHIC
cc.ortho_width=7000.0
cap.set_actor_location_and_rotation(unreal.Vector(-19000, -4000, 12000), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0), False, True)
cc.capture_scene(); cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131b_stage", "top_nw.png")
eas.destroy_actor(cap)
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if lab.startswith('SM_Salz_GE111_Car') or lab.startswith('BP_'):
        l=a.get_actor_location()
        if -22000<l.x<-14000:
            print(lab, round(l.x), round(l.y), round(l.z), round(a.get_actor_rotation().yaw,1))

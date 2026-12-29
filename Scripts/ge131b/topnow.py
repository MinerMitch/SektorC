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
cc.ortho_width=16000.0
cap.set_actor_location_and_rotation(unreal.Vector(-17600, -6200, 14000), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0), False, True)
cc.capture_scene(); cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131b_stage", "top_now.png")
eas.destroy_actor(cap)
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if lab in ('BP_Auto_Salzstrasse37','BP_SektorC_Offroad_Salzstrasse37') or lab.startswith('GE127_TrafficVeh') or lab.startswith('SM_Salz_GE111_Car'):
        l=a.get_actor_location(); o,e=a.get_actor_bounds(False)
        print('CAR', lab, round(l.x), round(l.y), round(l.z), round(a.get_actor_rotation().yaw,1), 'origin', round(o.x), round(o.y), 'ext', round(e.x), round(e.y))

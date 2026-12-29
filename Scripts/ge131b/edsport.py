import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ('BP_Auto_Salzstrasse37','BP_SektorC_Offroad_Salzstrasse37'):
        l=a.get_actor_location(); r=a.get_actor_rotation()
        print(a.get_actor_label(), l, r)
rt=unreal.RenderingLibrary.create_render_target2d(w, 1200, 1200, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d
cc.texture_target=rt
cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False
cc.capture_on_movement=False
cc.projection_type=unreal.CameraProjectionMode.ORTHOGRAPHIC
cc.ortho_width=3000.0
cap.set_actor_location_and_rotation(unreal.Vector(-14786, -7158, 12000), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0), False, True)
cc.capture_scene(); cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131b_stage", "ed_sport_top.png")
cap.set_actor_location_and_rotation(unreal.Vector(-14786-900, -7158-700, 2100), unreal.Rotator(roll=0.0, pitch=-8.0, yaw=38.0), False, True)
cc.projection_type=unreal.CameraProjectionMode.PERSPECTIVE
cc.capture_scene(); cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131b_stage", "ed_sport_side.png")
eas.destroy_actor(cap)

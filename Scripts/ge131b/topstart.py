import unreal, math
exec(open("D:/SektorC/Scripts/ge131/edpos131.py").read())
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ps=None
for a in eas.get_all_level_actors():
    if a.get_actor_label()=="SC_PlayerStart_Salzstrasse37": ps=a.get_actor_location()
rt=unreal.RenderingLibrary.create_render_target2d(w, 1600, 1600, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d
cc.texture_target=rt
cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False
cc.capture_on_movement=False
cc.projection_type=unreal.CameraProjectionMode.ORTHOGRAPHIC
cc.ortho_width=12000.0
cap.set_actor_location_and_rotation(unreal.Vector(ps.x, ps.y, ps.z+8000), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0), False, True)
cc.capture_scene(); cc.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge131b", "top_start.png")
print('center', ps)
eas.destroy_actor(cap)


import unreal, math, os
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
out_dir = "D:/SektorC/Screenshots/ge129"
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d
comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.capture_every_frame = False
comp.capture_on_movement = False
comp.fov_angle = 70.0
cap.set_actor_location_and_rotation(unreal.Vector(-13750.0, -7580.0, 4200.0), unreal.Rotator(0.0, -89.0, -127.9), False, True)
comp.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, out_dir, "editor_cars_top.png")
eas.destroy_actor(cap)
print("ok")


import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
c = cap.capture_component2d
c.texture_target = rt
c.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
c.capture_every_frame = False
c.capture_on_movement = False
c.projection_type = unreal.CameraProjectionMode.ORTHOGRAPHIC
c.ortho_width = 90000.0
cap.set_actor_location_and_rotation(unreal.Vector(-152000, -85000, 40000), unreal.Rotator(0.0, -90.0, -90.0), False, True)
c.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130", "before_05_ortho_area.png")
c.ortho_width = 30000.0
cap.set_actor_location_and_rotation(unreal.Vector(-145978, -81076, 40000), unreal.Rotator(0.0, -90.0, -90.0), False, True)
c.capture_scene()
unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130", "before_06_ortho_jct.png")
eas.destroy_actor(cap)
print("ok")

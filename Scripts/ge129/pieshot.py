import unreal, math
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
gw = ues.get_game_world()
out_dir = "D:/SektorC/Screenshots/ge129"
rt = unreal.RenderingLibrary.create_render_target2d(gw, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
def look(src, dst):
    dx, dy, dz = dst.x-src.x, dst.y-src.y, dst.z-src.z
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
cap = gw.spawn_actor(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d
comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.capture_every_frame = False
comp.capture_on_movement = False
comp.fov_angle = 80.0
pc = unreal.GameplayStatics.get_player_controller(gw, 0)
vp = pc.get_player_view_point()
print("view", vp)
shots = [
  ("pie_ps_view", vp[0], None),
  ("pie_cars_from_street", unreal.Vector(-18000.0, -4300.0, 2250.0), unreal.Vector(-19500.0, -3150.0, 2150.0)),
  ("pie_cars_close", unreal.Vector(-19000.0, -2400.0, 2400.0), unreal.Vector(-19550.0, -3100.0, 2150.0)),
]
for name, loc, tgt in shots:
    if tgt is None:
        cap.set_actor_location_and_rotation(loc, unreal.Rotator(0.0, vp[1].pitch, vp[1].yaw), False, True)
    else:
        cap.set_actor_location_and_rotation(loc, look(loc, tgt), False, True)
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(gw, rt, out_dir, name + ".png")
cap.destroy_actor()
print("ok")

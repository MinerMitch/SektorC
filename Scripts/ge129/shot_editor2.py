import unreal, math, os
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world() if les.is_in_play_in_editor() else ues.get_editor_world()
out_dir = "D:/SektorC/Screenshots/ge129"
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
def look(src, dst):
    dx, dy, dz = dst.x-src.x, dst.y-src.y, dst.z-src.z
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
if les.is_in_play_in_editor():
    pass
comp = cap.capture_component2d
comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.capture_every_frame = False
comp.capture_on_movement = False
comp.fov_angle = 80.0
A = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
for a in A:
    if a.get_actor_label() in ("BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37"):
        o, e = a.get_actor_bounds(False, True) if True else None
        print(a.get_actor_label(), a.get_actor_location())
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if isinstance(c, unreal.MeshComponent) and c.is_visible():
                oo, ee, rr = unreal.SystemLibrary.get_component_bounds(c)
                print("   ", c.get_name(), "org", round(oo.x), round(oo.y), round(oo.z), "ext", round(ee.x), round(ee.y), round(ee.z))
shots = [
  ("editor_cars_from_ps", unreal.Vector(-16559.0, -7215.0, 2150.0), unreal.Vector(-13700.0, -7550.0, 1900.0)),
  ("editor_cars_side", unreal.Vector(-13700.0, -5500.0, 2300.0), unreal.Vector(-13750.0, -7600.0, 1900.0)),
]
for name, loc, tgt in shots:
    cap.set_actor_location_and_rotation(loc, look(loc, tgt), False, True)
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, out_dir, name + ".png")
eas.destroy_actor(cap)
print("ok", w.get_name())

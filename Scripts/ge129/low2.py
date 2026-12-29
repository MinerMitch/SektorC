
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
out_dir = "D:/SektorC/Screenshots/ge129"
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d
comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
def look(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
def ground(x,y):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,60000), unreal.Vector(x,y,-20000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple()
    m = ""
    try:
        mm = t[10].get_material(0); m = mm.get_name() if mm else "None"
    except Exception: pass
    return t[4].z, (t[9].get_actor_label() if t[9] else '?'), m
spots = [
  ("low_cw_3200", (-220000, -112000), 12000, 60),
  ("low_cw_3800", (-245000, -130000), 12000, 60),
  ("low_cw_end", (-305000, -168000), 15000, 60),
  ("low_bldg_1184", (-75516, -34168), 6000, 60),
  ("low_nw_2559", (-203247, -102576), 6000, 60),
]
for name, p, hgt, fov in spots:
    z, lab, m = ground(*p)
    print(name, round(z), lab, m)
    comp.fov_angle = fov
    loc = (p[0] + hgt*0.6, p[1] + hgt*0.6, z + hgt*0.6)
    cap.set_actor_location_and_rotation(unreal.Vector(*loc), look(loc, (p[0], p[1], z)), False, True)
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, out_dir, name + ".png")
eas.destroy_actor(cap)
print("ok")

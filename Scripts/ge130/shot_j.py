
import unreal, math
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
def stack(x,y):
    out=[]; z0=60000.0
    for _ in range(8):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-20000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if not h: break
        t=h.to_tuple()
        if not t[0]: break
        a=t[9]; mat=""
        try:
            c=t[10]
            if c:
                m=c.get_material(0); mat=m.get_name() if m else "None"
        except Exception: pass
        out.append((round(t[4].z,1), (a.get_actor_label() if a else "?")[:30], mat[:28]))
        z0=t[4].z-1.5
    return out
print("junction", stack(-145817,-81743))
print("junction2", stack(-144500,-81200))
print("viewhit area", stack(-156272,-89607))
def look(src, dst):
    dx, dy, dz = dst.x-src.x, dst.y-src.y, dst.z-src.z
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
c = cap.capture_component2d
c.texture_target = rt
c.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
c.capture_every_frame = False
c.capture_on_movement = False
c.fov_angle = 80.0
jz = stack(-145817,-81743)
z = jz[0][0] if jz else 5100
shots = [
  ("before_02_kreuzung_wittgensdorfer", unreal.Vector(-145817-7000, -81743+3500, z+2800), unreal.Vector(-145817, -81743, z)),
  ("before_03_kreuzung_top", unreal.Vector(-145817, -81743, z+12000), None),
  ("before_04_viewport_area_top", unreal.Vector(-157000, -89000, z+12000), None),
]
for name, loc, tgt in shots:
    if tgt is None:
        rot = unreal.Rotator(0.0, -89.0, -30.0)
    else:
        rot = look(loc, tgt)
    cap.set_actor_location_and_rotation(loc, rot, False, True)
    c.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130", name + ".png")
eas.destroy_actor(cap)
print("ok")

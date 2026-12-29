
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
comp.fov_angle = 75.0
def look(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
def ground(x,y):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,60000), unreal.Vector(x,y,-20000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple()
    return t[4].z, (t[9].get_actor_label() if t[9] else '?')
spots = [
  ("low_leip_1050", (-68984, -31010), (-73000, -34000)),
  ("low_leip_1086", (-71425, -33304), (-74500, -32500)),
  ("low_leip_1128", (-73987, -33073), (-70000, -32000)),
  ("low_buried_2260", (-156984, -89340), (-162000, -93000)),
]
for name, p, q in spots:
    z, lab = ground(*p)
    print(name, round(z), lab)
    loc = (p[0], p[1], z + 350)
    zq, _ = ground(*q)
    cap.set_actor_location_and_rotation(unreal.Vector(*loc), look(loc, (q[0], q[1], zq + 50)), False, True)
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, out_dir, name + ".png")
eas.destroy_actor(cap)
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab.startswith("SM_Gelaende"):
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            print(lab, "visible", c.is_visible(), "hidden_in_game", c.get_editor_property("hidden_in_game"), "coll", c.get_collision_enabled(), c.get_editor_property("cast_shadow"))
print("ok")


import unreal, math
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
        a=t[9]
        out.append((round(t[4].z,1), (a.get_actor_label() if a else "?")))
        z0=t[4].z-1.5
    return out
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
def look(src, dst):
    dx, dy, dz = dst.x-src.x, dst.y-src.y, dst.z-src.z
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
c = cap.capture_component2d
c.texture_target = rt
c.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
c.capture_every_frame = False
c.capture_on_movement = False
# find junction: scan CRO hits in box and see where side road joins -> print rows with CRO only
for y in range(-89000, -81999, 500):
    line=[]
    for x in range(-156000, -137999, 500):
        labs=[s[1] for s in stack(x,y)]
        if labs and labs[0].startswith("GE118"): ch="R"
        elif labs and labs[0].startswith("CRO"): ch="C"
        elif any(l.startswith(("GE118","CRO")) for l in labs): ch="g"
        elif labs and labs[0].startswith("SM_Geb"): ch="B"
        else: ch="."
        line.append(ch)
    print(y, "".join(line))
print("x -156000..-138000 step 500")
z = 5000
# junction candidates printed later; take shot centered later
eas.destroy_actor(cap)

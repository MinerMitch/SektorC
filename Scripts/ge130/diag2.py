
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
def look(src, dst_):
    dx, dy, dz = dst_.x-src.x, dst_.y-src.y, dst_.z-src.z
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc = cap.capture_component2d
cc.texture_target = rt
cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame = False
cc.capture_on_movement = False
def shot(name, l, r, fov):
    cc.fov_angle = fov
    cap.set_actor_location_and_rotation(l, r, False, True)
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130", name + ".png")
vp=(unreal.Vector(-159766.3, -88672.6, 6686.36), unreal.Rotator(0.0, -26.4, -14.97))
J = unreal.Vector(-146500, -86800, 5000)
jl = unreal.Vector(-146500-9000, -86800-5000, 8500)
groups = {
 "cro": ["CRO_NWO_Roads_Overlay"],
 "ribbon": ["GE118_LeipzigerStr_Asphalt_Ribbon"],
 "terrain": ["SM_Gelaende_NordWest","SM_Gelaende_West"],
 "strnw": ["SM_Strassen_NordWest","SM_Strassen_West","SM_NWO_Bordsteine_NordWest","SM_NWO_Bordsteine_West"],
}
for g,labs in groups.items():
    comps=[]
    for lb in labs:
        a=acts.get(lb)
        if not a: continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.is_visible():
                c.set_visibility(False); comps.append(c)
    shot("d2_"+g+"_vp", vp[0], vp[1], 90.0)
    shot("d2_"+g+"_jct", jl, look(jl, J), 75.0)
    for c in comps: c.set_visibility(True)
eas.destroy_actor(cap)
print("ok")


import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
c = cap.capture_component2d; c.texture_target = rt
c.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
c.fov_angle = 70.0
def look(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
for name,lab,dm in [("chk_342","GE127_Lane_CityRing_CCW",341),("chk_1726","GE127_Lane_CityRing_CCW",1726),("chk_guard_out","GE129_Lane_B95_out",1380)]:
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    p=sp.get_location_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    f=sp.get_direction_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    src=(p.x-f.x*1500, p.y-f.y*1500, p.z+300)
    cap.set_actor_location_and_rotation(unreal.Vector(*src), look(src,(p.x+f.x*800,p.y+f.y*800,p.z)), False, True)
    c.capture_scene(); unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge129", name+".png")
    src2=(p.x,p.y,p.z+2500)
    cap.set_actor_location_and_rotation(unreal.Vector(*src2), unreal.Rotator(0,-90,0), False, True)
    c.capture_scene(); unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge129", name+"_top.png")
eas.destroy_actor(cap); print("ok")

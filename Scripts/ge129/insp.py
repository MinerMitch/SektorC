
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
out_dir = "D:/SektorC/Screenshots/ge129"
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d
comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.fov_angle = 70.0
def look(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
def lanept(lab, dm):
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    p=sp.get_location_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    f=sp.get_direction_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    return (p.x,p.y,p.z), (f.x,f.y)
spots=[("insp_infotafel","GE127_Lane_CityRing_CCW",265,1800,350),
       ("insp_house_b95out","GE129_Lane_B95_out",2670,2500,500),
       ("insp_house_b95in","GE129_Lane_B95_in",712,2500,500)]
for name,lab,dm,back,up in spots:
    p,f=lanept(lab,dm)
    loc=(p[0]-f[0]*back, p[1]-f[1]*back, p[2]+up)
    cap.set_actor_location_and_rotation(unreal.Vector(*loc), look(loc,p), False, True)
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, out_dir, name + ".png")
# top views
for name,loc,tgt in [("insp_shoulder_west_top",(-110000,-60000,20000),(-110000,-60001,5000)),
                     ("insp_nw_2559_top",(-203247,-102576,12000),(-203247,-102577,5400)),
                     ("insp_cw_3200_top",(-220000,-112000,16000),(-220000,-112001,5300))]:
    cap.set_actor_location_and_rotation(unreal.Vector(*loc), look(loc,tgt), False, True)
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, out_dir, name + ".png")
eas.destroy_actor(cap)
print("ok")

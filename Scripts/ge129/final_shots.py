
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
c = cap.capture_component2d; c.texture_target = rt
c.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
def look(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
def shot(name, src, dst=None, fov=75, rot=None):
    c.fov_angle = fov
    cap.set_actor_location_and_rotation(unreal.Vector(*src), rot if rot else look(src,dst), False, True)
    c.capture_scene(); unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge129", name+".png")
def P(l):
    p=acts[l].get_actor_location(); return (p.x,p.y,p.z)
a=P("BP_Auto_Salzstrasse37"); o=P("BP_SektorC_Offroad_Salzstrasse37")
mid=((a[0]+o[0])/2,(a[1]+o[1])/2,(a[2]+o[2])/2)
shot("final_01_start_both_cars", (mid[0]+1300, mid[1]-1100, mid[2]+500), mid, 80)
shot("final_02_start_street_traffic", (mid[0]-1500, mid[1]-2200, mid[2]+900), (mid[0]+1500, mid[1]+1500, mid[2]), 85)
shot("final_03_start_top", (mid[0], mid[1], mid[2]+6000), None, 70, unreal.Rotator(0,-90,0))
def lane_shot(name, lab, dm, back=1600, h=450, fov=75):
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    p=sp.get_location_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    f=sp.get_direction_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    shot(name, (p.x-f.x*back, p.y-f.y*back, p.z+h), (p.x+f.x*2500, p.y+f.y*2500, p.z), fov)
lane_shot("final_04_leipziger_traffic", "GE127_Lane_CityRing_CCW", 860, 1800, 500)
lane_shot("final_05_b95_traffic", "GE129_Lane_B95_out", 850, 1800, 500)
lane_shot("final_06_a72_traffic", "GE129_Lane_A72_south", 7921, 1800, 500)
lane_shot("final_07_b95_guardrail_spot", "GE129_Lane_B95_in", 2090, 1800, 450)
lane_shot("final_08_kreuz_b95_a72", "GE129_Lane_B95_out", 3400, 2500, 1200, 80)
eas.destroy_actor(cap); print("ok")

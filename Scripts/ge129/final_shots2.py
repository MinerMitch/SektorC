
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
def shot(name, src, dst=None, fov=75):
    c.fov_angle = fov
    cap.set_actor_location_and_rotation(unreal.Vector(*src), look(src,dst), False, True)
    c.capture_scene(); unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge129", name+".png")
def P(l):
    p=acts[l].get_actor_location(); return (p.x,p.y,p.z)
a=P("BP_Auto_Salzstrasse37"); o=P("BP_SektorC_Offroad_Salzstrasse37")
mid=((a[0]+o[0])/2,(a[1]+o[1])/2,(a[2]+o[2])/2)
sp=acts["GE127_Lane_Salzstrasse_SW"].get_component_by_class(unreal.SplineComponent)
q=sp.find_location_closest_to_world_location(unreal.Vector(*mid), unreal.SplineCoordinateSpace.WORLD)
f=sp.get_direction_at_distance_along_spline(sp.get_distance_along_spline_at_spline_input_key(sp.find_input_key_closest_to_world_location(unreal.Vector(*mid))), unreal.SplineCoordinateSpace.WORLD)
print(q, f)
for k,back in (("a",1500),("b",-1500)):
    src=(q.x+f.x*back, q.y+f.y*back, q.z+350)
    shot("final_02"+k, src, (mid[0]-f.x*back*0.5, mid[1]-f.y*back*0.5, mid[2]), 85)
def tvshot(name,l,back=1200):
    p=P(l); fw=acts[l].get_actor_forward_vector()
    shot(name,(p[0]-fw.x*back+250,p[1]-fw.y*back,p[2]+350),(p[0]+fw.x*800,p[1]+fw.y*800,p[2]),75)
tvshot("final_09_bergstrasse_traffic","GE127_TrafficVeh_12")
tvshot("final_02c","GE127_TrafficVeh_09", 900)
eas.destroy_actor(cap); print("ok")

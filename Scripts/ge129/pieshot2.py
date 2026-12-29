
import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
gw = ues.get_game_world()
print("pie", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(), "t", unreal.GameplayStatics.get_time_seconds(gw))
out_dir = "D:/SektorC/Screenshots/ge129"
rt = unreal.RenderingLibrary.create_render_target2d(gw, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
def look(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    return unreal.Rotator(0.0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx)))
cap = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0)); print("capworld", cap.get_world().get_name())
c = cap.capture_component2d; c.texture_target = rt
c.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
c.capture_every_frame = False; c.capture_on_movement = False
acts={a.get_actor_label():a for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Actor)}
def shot(name, src, dst, fov=75):
    c.fov_angle = fov
    cap.set_actor_location_and_rotation(unreal.Vector(*src), look(src,dst), False, True)
    c.capture_scene(); unreal.RenderingLibrary.export_render_target(gw, rt, out_dir, name+".png")
def P(l):
    p=acts[l].get_actor_location(); return (p.x,p.y,p.z)
a=P("BP_Auto_Salzstrasse37"); o=P("BP_SektorC_Offroad_Salzstrasse37")
mid=((a[0]+o[0])/2,(a[1]+o[1])/2,(a[2]+o[2])/2)
shot("pie_start_both_cars", (mid[0]+1300, mid[1]-1100, mid[2]+500), mid, 80)
shot("pie_start_street", (mid[0]-1600, mid[1]-1900, mid[2]+700), (mid[0]+800, mid[1]+900, mid[2]), 80)
# traffic near start
shot("pie_salz_traffic", (mid[0]+2500, mid[1]+1800, mid[2]+2200), (mid[0]-3000, mid[1]-3500, mid[2]), 80)
tv=[l for l in acts if "TrafficVeh" in l]
for l in sorted(tv):
    p=P(l); print(l, acts[l].get_editor_property("assigned_lane").get_actor_label(), tuple(round(v) for v in p))
for name,l in [("pie_leipziger_traffic","GE127_TrafficVeh_10"),("pie_b95_traffic","GE127_TrafficVeh_21"),("pie_a72_traffic","GE127_TrafficVeh_27")]:
    p=P(l); f=acts[l].get_actor_forward_vector()
    shot(name, (p[0]-f.x*1400 + 300, p[1]-f.y*1400, p[2]+450), (p[0]+f.x*1500, p[1]+f.y*1500, p[2]), 75)
unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(cap)
print("ok")

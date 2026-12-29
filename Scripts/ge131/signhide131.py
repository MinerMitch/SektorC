
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
rt=unreal.RenderingLibrary.create_render_target2d(w, 960, 540, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d; cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False
def shot(n, cx, cy, cz, tx, ty, tz, fov=55.0):
    dx,dy,dz=tx-cx, ty-cy, tz-cz
    yaw=math.degrees(math.atan2(dy,dx)); pitch=math.degrees(math.atan2(dz, math.hypot(dx,dy)))
    cap.set_actor_location_and_rotation(unreal.Vector(cx,cy,cz), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), False, True)
    cc.fov_angle=fov
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag10", n)
c=comp("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg")
L=c.get_instance_transform(44,True).translation
def views(tag):
    shot(tag+"_a.png", L.x-700, L.y-500, L.z+350, L.x, L.y, L.z+150)
    shot(tag+"_b.png", L.x+700, L.y+500, L.z+350, L.x, L.y, L.z+150)
    shot(tag+"_top.png", L.x, L.y-1, L.z+1500, L.x, L.y, L.z)
views("before")
c.set_visibility(False, True)
views("hidden")
c.set_visibility(True, True)
# list components overlapping near
box=unreal.SystemLibrary.box_overlap_components(w, unreal.Vector(L.x,L.y,L.z+100), unreal.Vector(300,300,300), [unreal.ObjectTypeQuery.ECC_WORLD_STATIC, unreal.ObjectTypeQuery.ECC_WORLD_DYNAMIC], None, [])
try:
    for comp_ in box[1]:
        print("OVERLAP", comp_.get_owner().get_actor_label(), comp_.get_name(), comp_.get_class().get_name())
except Exception as e:
    print("overlap err", e, box)
eas.destroy_actor(cap)


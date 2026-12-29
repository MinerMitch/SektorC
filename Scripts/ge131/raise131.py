
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
for lb,i,dz in [("HISM_NWO_Ampel_Ampel_Standard_Mast_PhaseB",9,208),("HISM_NWO_Ampel_Ampel_Ausleger_Hauptstrasse_PhaseA",36,186),("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg",44,238)]:
    c=comp(lb); t=c.get_instance_transform(i,True); L=t.translation
    nt=unreal.Transform(location=unreal.Vector(L.x,L.y,L.z+dz), rotation=t.rotation.rotator(), scale=t.scale3d)
    print(lb, i, c.update_instance_transform(i, nt, True, True, True), round(L.z), "->", round(L.z+dz))
rt=unreal.RenderingLibrary.create_render_target2d(w, 960, 540, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d; cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False
def shot(n, cx, cy, cz, tx, ty, tz, fov=60.0):
    dx,dy,dz=tx-cx, ty-cy, tz-cz
    yaw=math.degrees(math.atan2(dy,dx)); pitch=math.degrees(math.atan2(dz, math.hypot(dx,dy)))
    cap.set_actor_location_and_rotation(unreal.Vector(cx,cy,cz), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), False, True)
    cc.fov_angle=fov
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag15", n)
for lb,i in [("HISM_NWO_Ampel_Ampel_Standard_Mast_PhaseB",9),("HISM_NWO_Ampel_Ampel_Ausleger_Hauptstrasse_PhaseA",36),("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg",44),("HISM_NWO_Laterne_SM_Strassenlaterne",327)]:
    c=comp(lb); L=c.get_instance_transform(i,True).translation
    shot(lb[-8:]+str(i)+".png", L.x+800, L.y-600, L.z+500, L.x, L.y, L.z+250, 60)
    shot(lb[-8:]+str(i)+"b.png", L.x-800, L.y+600, L.z+500, L.x, L.y, L.z+250, 60)
eas.destroy_actor(cap)


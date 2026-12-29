
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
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
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag12", n)
items=[("lat327","HISM_NWO_Laterne_SM_Strassenlaterne",327),("amp9","HISM_NWO_Ampel_Ampel_Standard_Mast_PhaseB",9),
("amp36","HISM_NWO_Ampel_Ampel_Ausleger_Hauptstrasse_PhaseA",36),("sch306","HISM_NWO_Schild_Schild_306_Vorfahrtsstrasse",55),("sch314","HISM_NWO_Schild_Schild_314_Parken",11),
("vert87","HISM_NWO_Verteilerkasten",87),("info5","HISM_NWO_Infotafel",5),("pfl103","HISM_NWO_Pflanzkuebel",103),("pfl154","HISM_NWO_Pflanzkuebel",154),("lat39","HISM_GE123_P13_Dress_Laternen",39)]
for k,lb,i in items:
    c=comp(lb); L=c.get_instance_transform(i,True).translation
    shot(k+".png", L.x+1000, L.y+750, L.z+450, L.x, L.y, L.z+150)
    shot(k+"_b.png", L.x-1000, L.y-750, L.z+450, L.x, L.y, L.z+150)
eas.destroy_actor(cap)


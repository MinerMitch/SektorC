
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
rt=unreal.RenderingLibrary.create_render_target2d(w, 960, 540, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d; cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False
def shot(n, cx, cy, cz, tx, ty, tz, fov=65.0):
    dx,dy,dz=tx-cx, ty-cy, tz-cz
    yaw=math.degrees(math.atan2(dy,dx)); pitch=math.degrees(math.atan2(dz, math.hypot(dx,dy)))
    cap.set_actor_location_and_rotation(unreal.Vector(cx,cy,cz), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), False, True)
    cc.fov_angle=fov
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag5", n)
items=[("lat327","HISM_NWO_Laterne_SM_Strassenlaterne",327),("pfl118","HISM_NWO_Pflanzkuebel",118),("zaun499","HISM_NWO_Zaun_Schmiedeeisen",499),("zaun500","HISM_NWO_Zaun_Schmiedeeisen",500),
("ampmast9","HISM_NWO_Ampel_Ampel_Standard_Mast_PhaseB",9),("schalt63","HISM_NWO_Prop_SM_Schaltkasten",63),("sch350_44","HISM_NWO_Schild_Schild_350_Fussgaengerueberweg",44),
("schnee209","HISM_NWO_SM_Schneewall_Bordstein_A",209),("schnee210","HISM_NWO_SM_Schneewall_Bordstein_A",210)]
for k,lb,i in items:
    c=comp(lb); t=c.get_instance_transform(i,True); L=t.translation; b=c.static_mesh.get_bounds()
    ctr=t.transform_location(b.origin)
    rr=rib(L.x,L.y)
    print(k, "piv", round(L.x), round(L.y), round(L.z), "ctr", round(ctr.x), round(ctr.y), round(ctr.z), "ext", round(b.box_extent.x), round(b.box_extent.y), round(b.box_extent.z), "rib", [(round(q[0]),q[1]) for q in rr], "yaw", round(t.rotation.rotator().yaw), "scale", round(t.scale3d.x,2), round(t.scale3d.y,2), round(t.scale3d.z,2))
    x,y,z=ctr.x,ctr.y,ctr.z
    shot(k+"_hi.png", x+1400, y+1000, z+1500, x, y, z, 60)
    shot(k+"_lo.png", x+700, y+500, z+300, x, y, z, 70)
    shot(k+"_top.png", x, y-1, z+3000, x, y, z, 60)
a=acts.get("GE117_Ampel_kuechwald_L")
if a:
    L=a.get_actor_location(); o,e=a.get_actor_bounds(False)
    print("kuechwald", round(L.x), round(L.y), round(L.z), "bounds", round(o.x), round(o.y), round(o.z), round(e.x), round(e.y), round(e.z))
    shot("kuechwald_hi.png", o.x+1400, o.y+1000, o.z+1200, o.x, o.y, o.z, 60)
eas.destroy_actor(cap)


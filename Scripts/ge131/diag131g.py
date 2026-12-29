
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
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag13", n)
items=[("hyd90","HISM_SM_Hydrant_Unterflur",90),("hyd109","HISM_NWO_Prop_SM_Hydrant_Unterflur",109),("hyd133","HISM_NWO_Prop_SM_Hydrant_Unterflur",133),("hyd136","HISM_NWO_Prop_SM_Hydrant_Unterflur",136),
("schalt63","HISM_NWO_Prop_SM_Schaltkasten",63),("schnee209","HISM_NWO_SM_Schneewall_Bordstein_A",209),("schnee210","HISM_NWO_SM_Schneewall_Bordstein_A",210),
("zaun499","HISM_NWO_Zaun_Schmiedeeisen",499),("zaun500","HISM_NWO_Zaun_Schmiedeeisen",500),("pfl118","HISM_NWO_Pflanzkuebel",118)]
for k,lb,i in items:
    c=comp(lb); t=c.get_instance_transform(i,True); L=t.translation
    b=c.static_mesh.get_bounds(); ctr=t.transform_location(b.origin)
    print(k, "piv", round(L.x), round(L.y), round(L.z), "ctr", round(ctr.x), round(ctr.y), round(ctr.z), "ext", round(b.box_extent.x), round(b.box_extent.y), round(b.box_extent.z), "hidden", c.get_editor_property("hidden_in_game"))
    x,y,z=ctr.x,ctr.y,ctr.z
    shot(k+".png", x+900, y+700, z+600, x, y, z)
    shot(k+"_top.png", x, y-1, z+1800, x, y, z)
a=acts.get("GE117_Ampel_kuechwald_L")
o,e=a.get_actor_bounds(False)
print("kuechwald", a.get_actor_location(), o, e)
shot("kuech.png", o.x+1500, o.y+1100, o.z+500, o.x, o.y, o.z, 65)
shot("kuech_b.png", o.x-1500, o.y-1100, o.z+500, o.x, o.y, o.z, 65)
eas.destroy_actor(cap)


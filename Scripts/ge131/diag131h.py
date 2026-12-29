
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
rt=unreal.RenderingLibrary.create_render_target2d(w, 960, 540, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d; cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False
def shot(n, cx, cy, cz, tx, ty, tz, fov=50.0):
    dx,dy,dz=tx-cx, ty-cy, tz-cz
    yaw=math.degrees(math.atan2(dy,dx)); pitch=math.degrees(math.atan2(dz, math.hypot(dx,dy)))
    cap.set_actor_location_and_rotation(unreal.Vector(cx,cy,cz), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), False, True)
    cc.fov_angle=fov
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag17", n)
for k,lb,i in [("hyd90","HISM_SM_Hydrant_Unterflur",90),("hyd109","HISM_NWO_Prop_SM_Hydrant_Unterflur",109),("hyd133","HISM_NWO_Prop_SM_Hydrant_Unterflur",133),("hyd136","HISM_NWO_Prop_SM_Hydrant_Unterflur",136),
 ("schalt63","HISM_NWO_Prop_SM_Schaltkasten",63),("schnee209","HISM_NWO_SM_Schneewall_Bordstein_A",209),("schnee210","HISM_NWO_SM_Schneewall_Bordstein_A",210),
 ("zaun499","HISM_NWO_Zaun_Schmiedeeisen",499),("zaun500","HISM_NWO_Zaun_Schmiedeeisen",500),("pfl118","HISM_NWO_Pflanzkuebel",118)]:
    c=comp(lb); t=c.get_instance_transform(i,True); b=c.static_mesh.get_bounds(); ctr=t.transform_location(b.origin)
    top=t.transform_location(unreal.Vector(b.origin.x,b.origin.y,b.origin.z+b.box_extent.z)).z
    ign=[]; z0=top+5000; hits=[]
    for n in range(10):
        h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(ctr.x,ctr.y,z0), unreal.Vector(ctr.x,ctr.y,top-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
        if h is None: break
        tt=h.to_tuple()
        if not tt[0]: break
        a=tt[9]; hits.append((a.get_actor_label() if a else "?", round(tt[4].z)))
        ign.append(a); z0=tt[4].z-0.5
    print(k, "vis", c.is_visible(), "hiddenGame", c.get_editor_property("hidden_in_game"), "scale", t.scale3d, "top", round(top), "ext", round(b.box_extent.x), round(b.box_extent.y), round(b.box_extent.z), "col", c.get_collision_enabled(), hits)
    x,y,z=ctr.x,ctr.y,ctr.z
    shot(k+".png", x+350, y+250, top+250, x, y, top)
eas.destroy_actor(cap)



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
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag6", n)
def pole_target(L):
    best=None
    for k in range(72):
        ang=k*5*math.pi/180
        for d in range(50,2001,25):
            x,y=L.x+d*math.cos(ang), L.y+d*math.sin(ang)
            mm=mats(x,y)
            if 2 in mm and not ({0,1}&mm):
                if best is None or d<best[0]: best=(d,ang)
                break
    d,ang=best
    return L.x+(d+80)*math.cos(ang), L.y+(d+80)*math.sin(ang), d
for lb,i in [("HISM_NWO_Laterne_SM_Strassenlaterne",327),("HISM_NWO_Ampel_Ampel_Standard_Mast_PhaseB",9),("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg",44)]:
    c=comp(lb); t=c.get_instance_transform(i,True); L=t.translation
    nx,ny,d=pole_target(L)
    gz,gl=ground(nx,ny,L.z+1500); gz0,_=ground(L.x,L.y,L.z+1500)
    nz=L.z+(gz-gz0) if (gz is not None and gz0 is not None) else L.z
    nt=unreal.Transform(location=unreal.Vector(nx,ny,nz), rotation=t.rotation.rotator(), scale=t.scale3d)
    ok=c.update_instance_transform(i, nt, True, True, True)
    print("MOVED", lb, i, ok, "from", round(L.x), round(L.y), round(L.z), "to", round(nx), round(ny), round(nz), "d", d, "mats", sorted(mats(nx,ny)), gl)
    x,y,z=nx,ny,nz
    shot(lb[-14:]+str(i)+".png", x+900, y+700, z+600, x, y, z+150, 65)
    shot(lb[-14:]+str(i)+"_top.png", x, y-1, z+2500, x, y, z, 60)
# hidden items: trace down from above and list hits
for k,x,y,zt in [("lat327",-185686,-97617,6500),("pfl118",-197671,-98202,6500),("zaun499",-197320,-98232,6500)]:
    ign=[]; z0=zt
    hits=[]
    for n in range(10):
        h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,zt-6000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
        if h is None: break
        tt=h.to_tuple()
        if not tt[0]: break
        a=tt[9]; hits.append((a.get_actor_label() if a else "?", round(tt[4].z)))
        ign.append(a); z0=tt[4].z-0.5
    print("STACK", k, hits)
# snow walls
for i in (209,210):
    c=comp("HISM_NWO_SM_Schneewall_Bordstein_A"); t=c.get_instance_transform(i,True); L=t.translation
    print("schnee", i, round(L.x), round(L.y), round(L.z), "hidden", c.get_editor_property("hidden_in_game"), "vis", c.is_visible())
eas.destroy_actor(cap)


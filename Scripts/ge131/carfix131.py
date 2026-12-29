
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/dir131.py").read().split("cars=[")[0])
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
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag7", n)
def fp(t,b):
    pts=[]
    for fx in (-1,-0.75,-0.5,-0.25,0,0.25,0.5,0.75,1):
        for fy in (-1,-0.5,0,0.5,1):
            wp=t.transform_location(unreal.Vector(b.origin.x+fx*b.box_extent.x, b.origin.y+fy*b.box_extent.y, b.origin.z))
            pts.append((wp.x,wp.y))
    return pts
def cnt(pts,kinds): return sum(1 for x,y in pts if mats(x,y)&kinds)
cars=[("HISM_NWO_Auto_Limousine_Rot",1),("HISM_NWO_Auto_Limousine_Grau",5),("HISM_NWO_Auto_Limousine_Grau",19),("HISM_NWO_Auto_Kombi_Gruen",7)]
for lb,i in cars:
    c=comp(lb); t0=c.get_instance_transform(i,True); L=t0.translation; b=c.static_mesh.get_bounds()
    rd=roaddir(L.x,L.y)
    # choose road yaw closest to current yaw mod 180
    cur=t0.rotation.rotator().yaw
    cands=[rd, rd+180, rd-180]
    yaw=min(cands, key=lambda y: abs(((y-cur+180)%360)-180))
    best=None
    for k in range(72):
        ang=k*5*math.pi/180
        for d in range(0,1501,25):
            x,y=L.x+d*math.cos(ang), L.y+d*math.sin(ang)
            t=unreal.Transform(location=unreal.Vector(x,y,L.z), rotation=unreal.Rotator(roll=0.0,pitch=0.0,yaw=yaw), scale=t0.scale3d)
            pts=fp(t,b)
            if cnt(pts,{0,1})==0:
                sc=cnt(pts,{2})
                if best is None or (sc, d)<(best[0], best[1]): best=(sc,d,x,y)
                break
    sc,d,nx,ny=best
    gz,gl=ground(nx,ny,L.z+1500); gz0,_=ground(L.x,L.y,L.z+1500)
    nz=L.z+(gz-gz0) if (gz is not None and gz0 is not None) else L.z
    nt=unreal.Transform(location=unreal.Vector(nx,ny,nz), rotation=unreal.Rotator(roll=0.0,pitch=0.0,yaw=yaw), scale=t0.scale3d)
    ok=c.update_instance_transform(i, nt, True, True, True)
    print("CAR", lb, i, ok, "yaw", round(cur), "->", round(yaw), "roaddir", rd, "moved", d, "to", round(nx), round(ny), round(nz), "sidewalkPts", sc)
    shot(lb[-10:]+str(i)+"_top.png", nx, ny-1, nz+2200, nx, ny, nz, 55)
    shot(lb[-10:]+str(i)+".png", nx+1000, ny+800, nz+600, nx, ny, nz+60, 65)
shot("sign44.png", L.x+600 if False else -74535+600, -33689+450, 3444+250, -74535, -33689, 3444+130, 60)
eas.destroy_actor(cap)


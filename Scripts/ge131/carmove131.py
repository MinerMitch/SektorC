
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
moves=[("HISM_NWO_Auto_Limousine_Rot",1,26.0,-172275,-97291),("HISM_NWO_Auto_Limousine_Grau",5,-144.0,-81634,-39112),
("HISM_NWO_Auto_Limousine_Grau",19,-154.0,-141920,-82740),("HISM_NWO_Auto_Kombi_Gruen",7,-51.0,-95605,-48773)]
for lb,i,yaw,nx,ny in moves:
    c=comp(lb); t=c.get_instance_transform(i, True); L=t.translation
    gz,gl=ground(nx,ny,L.z+1500); gz0,_=ground(L.x,L.y,L.z+1500)
    nz=L.z+(gz-gz0) if (gz is not None and gz0 is not None) else L.z
    nt=unreal.Transform(location=unreal.Vector(nx,ny,nz), rotation=unreal.Rotator(roll=0.0,pitch=0.0,yaw=yaw), scale=t.scale3d)
    ok=c.update_instance_transform(i, nt, True, True, True)
    print("CARMOVED", lb, i, ok, round(nx), round(ny), round(nz), "ground", gl, gz and round(gz))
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
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag4", n)
for lb,i,yaw,nx,ny in moves:
    c=comp(lb); z=c.get_instance_transform(i, True).translation.z
    shot(lb[-12:]+str(i)+".png", nx+1100, ny+800, z+700, nx, ny, z+60)
    shot(lb[-12:]+str(i)+"_b.png", nx-1300, ny-500, z+500, nx, ny, z+60)
    shot(lb[-12:]+str(i)+"_top.png", nx, ny-1, z+2500, nx, ny, z, 60)
eas.destroy_actor(cap)


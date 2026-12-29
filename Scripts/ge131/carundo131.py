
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
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag8", n)
restore=[("HISM_NWO_Auto_Limousine_Rot",1,26.0),("HISM_NWO_Auto_Limousine_Grau",5,-144.0),("HISM_NWO_Auto_Limousine_Grau",19,-154.0),("HISM_NWO_Auto_Kombi_Gruen",7,-51.0)]
for lb,i,yaw in restore:
    c=comp(lb); t=c.get_instance_transform(i,True)
    nt=unreal.Transform(location=t.translation, rotation=unreal.Rotator(roll=0.0,pitch=0.0,yaw=yaw), scale=t.scale3d)
    c.update_instance_transform(i, nt, True, True, True)
def roadaxis(x,y):
    # PCA of asphalt sample points within 25m
    pts=[]
    for dx in range(-2500,2501,100):
        for dy in range(-2500,2501,100):
            if 0 in mats(x+dx,y+dy): pts.append((dx,dy))
    if len(pts)<5: return None, len(pts)
    mx=sum(p[0] for p in pts)/len(pts); my=sum(p[1] for p in pts)/len(pts)
    sxx=sum((p[0]-mx)**2 for p in pts); syy=sum((p[1]-my)**2 for p in pts); sxy=sum((p[0]-mx)*(p[1]-my) for p in pts)
    ang=0.5*math.atan2(2*sxy, sxx-syy)
    return math.degrees(ang), len(pts)
for lb,i,yaw in restore:
    c=comp(lb); t=c.get_instance_transform(i,True); L=t.translation
    a,n=roadaxis(L.x,L.y)
    print(lb, i, "yaw", yaw, "pca axis", a and round(a,1), "n", n)
    shot(lb[-10:]+str(i)+"_top.png", L.x, L.y-1, L.z+2200, L.x, L.y, L.z, 55)
eas.destroy_actor(cap)


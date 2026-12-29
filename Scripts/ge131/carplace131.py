
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
cars=[("HISM_NWO_Auto_Limousine_Rot",1,116.0),("HISM_NWO_Auto_Limousine_Grau",5,-54.0),("HISM_NWO_Auto_Limousine_Grau",19,-64.0),("HISM_NWO_Auto_Kombi_Gruen",7,39.0)]
def fp(t,b):
    pts=[]
    for fx in (-1,-0.75,-0.5,-0.25,0,0.25,0.5,0.75,1):
        for fy in (-1,-0.5,0,0.5,1):
            wp=t.transform_location(unreal.Vector(b.origin.x+fx*b.box_extent.x, b.origin.y+fy*b.box_extent.y, b.origin.z))
            pts.append((wp.x,wp.y))
    return pts
def count(pts, kinds):
    return sum(1 for x,y in pts if mats(x,y)&kinds)
for lb,i,yaw0 in cars:
    c=comp(lb); t0=c.get_instance_transform(i, True); L=t0.translation; b=c.static_mesh.get_bounds()
    print("==", lb, i, "at", round(L.x), round(L.y), "yaw", round(t0.rotation.rotator().yaw))
    res=[]
    for yaw in (yaw0-90, yaw0+90, yaw0):
        for k in range(36):
            ang=k*10*math.pi/180
            for d in range(0,1501,25):
                x,y=L.x+d*math.cos(ang), L.y+d*math.sin(ang)
                t=unreal.Transform(location=unreal.Vector(x,y,L.z), rotation=unreal.Rotator(roll=0.0,pitch=0.0,yaw=yaw), scale=t0.scale3d)
                pts=fp(t,b)
                if count(pts,{0,1})==0:
                    side=count(pts,{2})
                    res.append((d, round(yaw), round(math.degrees(ang)), round(x), round(y), "sidewalkPts", side, "of", len(pts)))
                    break
    res.sort()
    for r in res[:8]: print("   ", r)


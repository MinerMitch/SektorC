
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/carplace131.py").read().split("for lb,i,yaw0 in cars:")[0])
for lb,i,yaw0 in cars:
    c=comp(lb); t0=c.get_instance_transform(i, True); L=t0.translation; b=c.static_mesh.get_bounds()
    print("==", lb, i)
    res=[]
    for yaw in (yaw0-90, yaw0+90):
        for k in range(36):
            ang=k*10*math.pi/180
            for d in range(0,1201,25):
                x,y=L.x+d*math.cos(ang), L.y+d*math.sin(ang)
                t=unreal.Transform(location=unreal.Vector(x,y,L.z), rotation=unreal.Rotator(roll=0.0,pitch=0.0,yaw=yaw), scale=t0.scale3d)
                pts=fp(t,b)
                if count(pts,{0,1,2})==0:
                    res.append((d, round(yaw), round(math.degrees(ang)), round(x), round(y)))
                    break
    res.sort()
    for r in res[:6]: print("   nograsscheck", r)
    # also allow sidewalk partially: minimize sidewalk pts, off road
    res2=[]
    for yaw in (yaw0-90, yaw0+90):
        for k in range(36):
            ang=k*10*math.pi/180
            bestd=None
            for d in range(0,1201,25):
                x,y=L.x+d*math.cos(ang), L.y+d*math.sin(ang)
                t=unreal.Transform(location=unreal.Vector(x,y,L.z), rotation=unreal.Rotator(roll=0.0,pitch=0.0,yaw=yaw), scale=t0.scale3d)
                pts=fp(t,b)
                if count(pts,{0,1})==0:
                    res2.append((count(pts,{2}), d, round(yaw), round(math.degrees(ang)), round(x), round(y)))
                    break
    res2.sort()
    for r in res2[:4]: print("   minwalk", r)



import unreal, math
exec(open("D:/SektorC/Scripts/ge131/carplace131.py").read().split("for lb,i,yaw0 in cars:")[0])
for lb,i,yaw0 in cars:
    c=comp(lb); t0=c.get_instance_transform(i,True); L=t0.translation; b=c.static_mesh.get_bounds()
    def roadpts(x,y,kinds): return sum(1 for p in fp(unreal.Transform(location=unreal.Vector(x,y,L.z), rotation=unreal.Rotator(roll=0.0,pitch=0.0,yaw=0), scale=t0.scale3d), b) if mats(*p)&kinds)
    # road direction: direction along which asphalt is continuous from nearest asphalt point
    best=None
    for yaw in range(-90,90,2):
        t=unreal.Transform(location=unreal.Vector(L.x,L.y,L.z), rotation=unreal.Rotator(roll=0.0,pitch=0.0,yaw=yaw), scale=t0.scale3d)
        f=t.transform_direction(unreal.Vector(1,0,0))
        s=0
        for k in range(-12,13):
            for lat in (-600,0,600):
                x=L.x+f.x*k*200 - f.y*lat; y=L.y+f.y*k*200 + f.x*lat
                if 0 in mats(x,y): s+=1
        if best is None or s>best[0]: best=(s,yaw)
    print("==", lb, i, "road yaw est", best)
    res=[]
    for k in range(72):
        ang=k*5*math.pi/180
        for d in range(0,2001,25):
            x,y=L.x+d*math.cos(ang), L.y+d*math.sin(ang)
            bad=False
            for dyaw in (best[1], best[1]+180):
                t=unreal.Transform(location=unreal.Vector(x,y,L.z), rotation=unreal.Rotator(roll=0.0,pitch=0.0,yaw=dyaw), scale=t0.scale3d)
                if count(fp(t,b),{0,1,2})>0: bad=True
            if not bad:
                res.append((d, round(math.degrees(ang)), round(x), round(y))); break
    res.sort()
    for r in res[:6]: print("   ", r)


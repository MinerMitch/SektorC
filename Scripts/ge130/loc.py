
import json, math
osm = json.load(open(r"D:\SektorC\FixPass_GE117\osm_inner_centerline.json"))
salz = osm["salzstrasse"]; leip = osm["leipziger_strasse"]
cam = (-159766.3, -88672.6)
def dist_seg(p,a,b):
    ax,ay=a; bx,by=b; dx,dy=bx-ax,by-ay
    L2=dx*dx+dy*dy
    t=0 if L2==0 else max(0,min(1,((p[0]-ax)*dx+(p[1]-ay)*dy)/L2))
    return math.hypot(p[0]-ax-t*dx, p[1]-ay-t*dy), t
pts=[tuple(p[:2]) for p in salz]+[tuple(p[:2]) for p in leip[1:]]
cum=[0]
for i in range(1,len(pts)): cum.append(cum[-1]+math.hypot(pts[i][0]-pts[i-1][0], pts[i][1]-pts[i-1][1]))
best=min(range(len(pts)-1), key=lambda i: dist_seg(cam, pts[i], pts[i+1])[0])
d,t=dist_seg(cam, pts[best], pts[best+1])
print("cam nearest route seg", best, "dist m", round(d/100), "s m", round((cum[best]+t*(cum[best+1]-cum[best]))/100), "salz pts", len(salz))
print("salz start", salz[0], "jct", salz[-1])
full = json.load(open(r"D:\SektorC\Generated\GE86_GTA_World\osm_full_chemnitz.json"))
print(type(full), list(full.keys())[:20] if isinstance(full, dict) else len(full))

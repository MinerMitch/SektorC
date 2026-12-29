
import json, math
osm = json.load(open(r"D:\SektorC\FixPass_GE117\osm_inner_centerline.json"))
salz = osm["salzstrasse"]; leip = osm["leipziger_strasse"]
pts=[tuple(p[:2]) for p in salz]+[tuple(p[:2]) for p in leip[1:]]
cum=[0]
for i in range(1,len(pts)): cum.append(cum[-1]+math.hypot(pts[i][0]-pts[i-1][0], pts[i][1]-pts[i-1][1]))
cam=(-159766.3,-88672.6)
ds=[(math.hypot(p[0]-cam[0], p[1]-cam[1]), i) for i,p in enumerate(pts)]
ds.sort()
for d,i in ds[:5]: print("near cam", i, round(d/100), round(cum[i]/100), [round(v) for v in pts[i]])
for i in range(len(pts)):
    if 100000 < -pts[i][0] < 215000 and 70000 < -pts[i][1] < 100000:
        print(i, round(cum[i]/100), [round(v) for v in pts[i]])

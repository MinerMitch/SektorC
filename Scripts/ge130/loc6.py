
import json, math
osm = json.load(open(r"D:\SektorC\FixPass_GE117\osm_inner_centerline.json"))
salz = osm["salzstrasse"]; leip = osm["leipziger_strasse"]
pts=[tuple(p[:2]) for p in salz]+[tuple(p[:2]) for p in leip[1:]]
for i in range(20, 40):
    print(i, [round(v) for v in pts[i]], "leipidx", i-(len(salz)-1))
for i in range(len(salz)-3, len(salz)+12):
    print("j", i, [round(v) for v in pts[i]])


import json, math
inner = [(p["x"], p["y"], p["z"]) for p in json.load(open(r"D:\SektorC\FixPass_GE117\snapped_inner_route.json"))]
b95 = [tuple(p) for p in json.load(open(r"D:\SektorC\FixPass_GE116\b95_smoothed.json"))["points"]]
a72 = [(p[0]*100, p[1]*100, p[2]*100) for p in json.load(open(r"D:\SektorC\A72_Extended_16km\a72_16km_meta.json"))["centerline_100m"]]
def nearest(p, pts):
    best = min(range(len(pts)), key=lambda i: math.hypot(pts[i][0]-p[0], pts[i][1]-p[1]))
    return best, round(math.hypot(pts[best][0]-p[0], pts[best][1]-p[1])/100)
for i in range(0, len(inner), 20):
    print("inner", i, [round(v) for v in inner[i]], "-> b95", nearest(inner[i], b95), "-> a72", nearest(inner[i], a72))
print("inner end", nearest(inner[-1], b95), nearest(inner[-1], a72))
for i in range(0, len(b95), 40):
    print("b95", i, [round(v) for v in b95[i]], "-> inner", nearest(b95[i], inner), "-> a72", nearest(b95[i], a72))
print("b95 end", [round(v) for v in b95[-1]], nearest(b95[-1], a72))
print("a72 0..3", [[round(v) for v in p] for p in a72[:4]])

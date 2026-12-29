import json, math
inner = json.load(open(r"D:\SektorC\FixPass_GE117\snapped_inner_route.json"))
b = json.load(open(r"D:\SektorC\FixPass_GE116\b95_smoothed.json"))["points"]
m = json.load(open(r"D:\SektorC\A72_Extended_16km\a72_16km_meta.json"))
a = [[p[0]*100, p[1]*100, p[2]*100] for p in m["centerline_100m"]]
def d(p,q): return math.hypot(p[0]-q[0], p[1]-q[1])
# for each inner point, nearest b95
for i in range(0, len(inner), 12):
    p = inner[i]
    nb = min(range(len(b)), key=lambda k: d((p["x"],p["y"]), b[k]))
    print("inner", i, round(p["x"]), round(p["y"]), "nearest b95", nb, round(d((p["x"],p["y"]), b[nb])))
p = inner[-1]
print("inner end", p)
print("nearest a72 to inner end", min(d((p["x"],p["y"]), q) for q in a))
for i in range(0, len(b), 30):
    na = min(d(b[i], q) for q in a)
    print("b95", i, [round(v) for v in b[i]], "nearest a72", round(na))
print("b95 end nearest a72", round(min(d(b[-1], q) for q in a)), "idx", min(range(len(a)), key=lambda k: d(b[-1], a[k])))

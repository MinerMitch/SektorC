import unreal, json
osm = json.load(open(r"D:SektorCFixPass_GE117osm_inner_centerline.json"))
print(list(osm.keys()))
for k in osm:
    v=osm[k]
    if isinstance(v, list):
        print(k, len(v), v[0], v[len(v)//2], v[-1])

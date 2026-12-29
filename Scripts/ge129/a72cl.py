import json
m = json.load(open(r"D:\SektorC\A72_Extended_16km\a72_16km_meta.json"))
cl = m["centerline_100m"]
for i in range(0, len(cl), 8):
    print(i, cl[i])
print(len(cl)-1, cl[-1])

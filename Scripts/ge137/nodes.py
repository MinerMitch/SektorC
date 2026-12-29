import re, collections
t = open(r"D:\SektorC\Scripts\ge137\spruceA_export.copy", encoding="utf-8", errors="replace").read()
i = t.find("NaniteAssemblyData=")
seg = t[i:]
parts = re.findall(r'MeshObjectPath="([^"]+)"', seg.split("Nodes=")[0])
print("parts", len(parts))
for n,p in enumerate(parts):
    print(n, p.split("/")[-1])
idx = [int(x) for x in re.findall(r"PartIndex=(\d+)", seg)]
c = collections.Counter(idx)
print("nodes", len(idx))
for k in sorted(c):
    print(k, c[k], parts[k].split("/")[-1] if k < len(parts) else "?")

import re, json
out = {}
for L in "ABCD":
    pass
t = open(r"D:\SektorC\Scripts\ge137\spruceA_export.copy", encoding="utf-8", errors="replace").read()
i = t.find("NaniteAssemblyData=")
seg = t[i:]
parts_txt = seg.split("Nodes=")[0]
parts = re.findall(r'MeshObjectPath="([^"]+)"', parts_txt)
nodes = []
pat = re.compile(r"\(PartIndex=(\d+),Transform=\(Rotation=\(X=([-0-9.]+),Y=([-0-9.]+),Z=([-0-9.]+),W=([-0-9.]+)\),Translation=\(X=([-0-9.]+),Y=([-0-9.]+),Z=([-0-9.]+)\),Scale3D=\(X=([-0-9.]+),Y=([-0-9.]+),Z=([-0-9.]+)\)\)")
for m in pat.finditer(seg):
    nodes.append([int(m.group(1))] + [float(m.group(k)) for k in range(2, 12)])
print("parts", len(parts), "nodes", len(nodes))
json.dump({"parts": parts, "nodes": nodes}, open(r"D:\SektorC\Scripts\ge137\asm_A.json", "w"))

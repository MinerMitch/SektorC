
import json, numpy as np
from collections import Counter
d = json.load(open(r"D:\SektorC\Scripts\ge130\roadverts.json"))
R = d["GE118_LeipzigerStr_Asphalt_Ribbon"]
V = np.array(R["V"]); T = np.array(R["T"]); M = np.array(R["M"])
print("ribbon bounds", V.min(0), V.max(0))
for m in range(4):
    idx = np.unique(T[M==m])
    print("mat", m, "verts", len(idx), "z", V[idx][:,2].min(), V[idx][:,2].max())
# triangle areas and edge lengths for asphalt
A = T[M==0]
cen = V[A].mean(1)
print("asphalt tri count", len(A))
# order asphalt triangles along road: print centroids sorted by x
order = np.argsort(cen[:,0])
for i in order[::6]:
    print("  cen", np.round(cen[i],0), "mat0")
np.savez(r"D:\SektorC\Scripts\ge130\ribbon.npz", V=V, T=T, M=M)

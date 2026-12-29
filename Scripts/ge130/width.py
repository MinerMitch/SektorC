
import json, numpy as np
d = json.load(open(r"D:\SektorC\Scripts\ge130\roadverts.json"))
def load(k):
    o=d[k]; return np.array(o["V"],float), np.array(o["T"],int), np.array(o["M"],int)
RV,RT,RM = load("GE118_LeipzigerStr_Asphalt_Ribbon")
av = RV[np.unique(RT[RM==0])]
cs = av[np.argsort(av[:,0])]
print("asphalt verts", len(cs))
# unique x roughly
xs = np.unique(np.round(cs[:,0]/100))
print("unique x m", len(xs))
for i in np.linspace(0, len(cs)-1, 10).astype(int):
    c = cs[i]
    dd = np.hypot(av[:,0]-c[0], av[:,1]-c[1])
    nb = av[dd<4000]
    p = nb[:,:2]-nb[:,:2].mean(0)
    _,_,vt = np.linalg.svd(p)
    dirv = vt[0]; nrm = np.array([-dirv[1], dirv[0]])
    print("station", np.round(c[:2]).astype(int))
    for m in range(4):
        vv = RV[np.unique(RT[RM==m])]
        rel = vv[:,:2]-c[:2]
        along = rel @ dirv
        lat = rel @ nrm
        sel = np.abs(along)<250
        if sel.sum()==0: print("  mat", m, "none"); continue
        print("  mat", m, "lat cm", round(lat[sel].min()), round(lat[sel].max()), "z rel", round(vv[sel,2].min()-c[2]), round(vv[sel,2].max()-c[2]), "n", int(sel.sum()))

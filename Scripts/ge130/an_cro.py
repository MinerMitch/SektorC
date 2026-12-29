
import json, numpy as np
d = json.load(open(r"D:\SektorC\Scripts\ge130\roadverts.json"))
def load(k):
    o=d[k]; return np.array(o["V"],float), np.array(o["T"],int), np.array(o["M"],int)
RV,RT,RM = load("GE118_LeipzigerStr_Asphalt_Ribbon")
cell=500.0
def hash_tris(V,T,idx):
    H={}
    for ti in idx:
        p=V[T[ti]][:,:2]
        x0,y0=p.min(0); x1,y1=p.max(0)
        for i in range(int(x0//cell), int(x1//cell)+1):
            for j in range(int(y0//cell), int(y1//cell)+1):
                H.setdefault((i,j),[]).append(ti)
    return H
def bary(V,T,ti,x,y):
    a,b,c=V[T[ti]]
    den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(den)<1e-9: return None
    u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den
    v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den
    w=1-u-v
    if u<-1e-6 or v<-1e-6 or w<-1e-6: return None
    return u*a[2]+v*b[2]+w*c[2]
HR=hash_tris(RV,RT,np.arange(len(RT)))
def ribbon_at(x,y):
    res=[]
    for ti in HR.get((int(x//cell),int(y//cell)),[]):
        z=bary(RV,RT,ti,x,y)
        if z is not None: res.append((z, RM[ti]))
    return res
# ribbon asphalt centerline approx: use asphalt triangle centroids
ac = RV[RT[RM==0]].mean(1)
np.save(r"D:\SektorC\Scripts\ge130\ribbon_asph_cen.npy", ac)
CV,CT,CM = load("CRO_NWO_Roads_Overlay")
cen = CV[CT].mean(1)
# distance to nearest asphalt centroid
from collections import Counter
cnt=Counter()
samples=[]
for ti in range(len(CT)):
    x,y,z=cen[ti]
    if x<-210000 or x>-55000 or y<-110000 or y>-18000: continue
    dd = np.hypot(ac[:,0]-x, ac[:,1]-y).min()
    if dd>3500: continue
    rr=ribbon_at(x,y)
    inside = len(rr)>0
    if inside:
        rz,rm=min(rr,key=lambda q:abs(q[0]-z)); dz=z-rz
        band = "in:" + ("below" if dz<-5 else ("near" if dz<=5 else "above"))
    else:
        band = "out"
    cnt[(int(CM[ti]), band, int(dd//500)*5)] += 1
for k in sorted(cnt):
    if cnt[k]>=20: print("cromat",k[0],k[1],"dist_m",k[2],cnt[k])


import json, numpy as np
from collections import Counter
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
        if z is not None: res.append((z, int(RM[ti])))
    return res
plan=json.load(open(r"D:\SektorC\Scripts\ge130\plan.json"))
dele=set(plan["del"]["CRO_NWO_Roads_Overlay"])
V,T,M=load("CRO_NWO_Roads_Overlay")
cnt=Counter(); dzs={}
for ti in dele:
    c=V[T[ti]].mean(0)
    rr=ribbon_at(c[0],c[1])
    if not rr: key=("outside",int(M[ti]))
    else:
        # top ribbon mat
        z,m=max(rr)
        key=(m,int(M[ti]))
        dzs.setdefault(key,[]).append(c[2]-z)
    cnt[key]+=1
for k,v in sorted(cnt.items(), key=str):
    a=np.array(dzs.get(k,[0]))
    print(k, v, "dz median", round(float(np.median(a)),1), "p10", round(float(np.percentile(a,10)),1), "p90", round(float(np.percentile(a,90)),1))
# CRO triangles near ribbon but not deleted: within ribbon? none by definition if centroid inside and above

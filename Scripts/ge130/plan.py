
import json, numpy as np
d = json.load(open(r"D:\SektorC\Scripts\ge130\roadverts.json"))
def load(k):
    o=d[k]; return np.array(o["V"],float), np.array(o["T"],int), np.array(o["M"],int)
RV,RT,RM = load("GE118_LeipzigerStr_Asphalt_Ribbon")
cell=500.0
def hash_tris(V,T,idx,pad=0.0):
    H={}
    for ti in idx:
        p=V[T[ti]][:,:2]
        x0,y0=p.min(0)-pad; x1,y1=p.max(0)+pad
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
out={}
for k,dzoff in [("CRO_NWO_Roads_Overlay",0.0)]:
    V,T,M=load(k)
    dele=[]
    for ti in range(len(T)):
        pts=V[T[ti]]
        cen=pts.mean(0)
        samples=[cen]+[ (cen+p)/2 for p in pts]
        hit=False
        for s in samples:
            rr=ribbon_at(s[0],s[1])
            if rr:
                rz=max(q[0] for q in rr)
                # remove if the CRO surface is not far below the ribbon (visible or z-fighting) ; also if above
                if s[2] > rz-40:
                    hit=True; break
        if hit: dele.append(ti)
    out[k]=dele
    print(k, "delete", len(dele), "of", len(T))
# terrain: find vertices under ribbon footprint that are higher than ribbon - 8cm
terr={}
for k in ["SM_Gelaende_NordWest","SM_Gelaende_West"]:
    V,T,M=load(k)
    mv=[]
    for vi in range(len(V)):
        x,y,z=V[vi]
        rr=ribbon_at(x,y)
        if not rr: continue
        rz=max(q[0] for q in rr)
        if z > rz-8:
            mv.append((int(vi), float(rz-25)))
    terr[k]=mv
    print(k, "verts to lower", len(mv))
json.dump({"del":out, "terr":terr}, open(r"D:\SektorC\Scripts\ge130\plan.json","w"))

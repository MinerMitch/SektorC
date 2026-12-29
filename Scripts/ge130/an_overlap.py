
import json, numpy as np
d = json.load(open(r"D:\SektorC\Scripts\ge130\roadverts.json"))
def load(k):
    o=d[k]; return np.array(o["V"],float), np.array(o["T"],int), np.array(o["M"],int)
RV,RT,RM = load("GE118_LeipzigerStr_Asphalt_Ribbon")
# build spatial hash of ribbon triangles (xy)
cell=1000.0
def hash_tris(V,T,idx):
    H={}
    for ti in idx:
        p=V[T[ti]][:,:2]
        x0,y0=p.min(0); x1,y1=p.max(0)
        for i in range(int(x0//cell), int(x1//cell)+1):
            for j in range(int(y0//cell), int(y1//cell)+1):
                H.setdefault((i,j),[]).append(ti)
    return H
def bary_z(V,T,ti,x,y):
    a,b,c=V[T[ti]]
    den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(den)<1e-9: return None
    u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den
    v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den
    w=1-u-v
    if u<-1e-6 or v<-1e-6 or w<-1e-6: return None
    return u*a[2]+v*b[2]+w*c[2]
allidx=np.arange(len(RT))
HR=hash_tris(RV,RT,allidx)
def ribbon_at(x,y):
    res=[]
    for ti in HR.get((int(x//cell),int(y//cell)),[]):
        z=bary_z(RV,RT,ti,x,y)
        if z is not None: res.append((z, RM[ti]))
    return res
box=(-215000,-50000,-115000,-15000)
for k in ["CRO_NWO_Roads_Overlay","SM_Strassen_NordWest","SM_Strassen_West","SM_NWO_Bordsteine_NordWest","SM_NWO_Bordsteine_West","SM_Gelaende_NordWest","SM_Gelaende_West"]:
    V,T,M=load(k)
    cen=V[T].mean(1)
    inb=(cen[:,0]>box[0])&(cen[:,0]<box[1])&(cen[:,1]>box[2])&(cen[:,1]<box[3])
    stats={}
    for ti in np.where(inb)[0]:
        x,y,z=cen[ti]
        rr=ribbon_at(x,y)
        if not rr: continue
        # nearest ribbon surface by z
        rz, rm = min(rr, key=lambda q: abs(q[0]-z))
        dz=z-rz
        band = "below<-30" if dz<-30 else ("below" if dz<-3 else ("near" if dz<=3 else ("above" if dz<=60 else "above>60")))
        key=(int(M[ti]), int(rm), band)
        stats[key]=stats.get(key,0)+1
    print("==",k)
    for key in sorted(stats): print("   othermat",key[0],"ribbonmat",key[1],key[2],stats[key])

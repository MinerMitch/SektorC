
import json, numpy as np
d = json.load(open(r"D:\SektorC\Scripts\ge130\roadverts.json"))
RV=np.array(d["GE118_LeipzigerStr_Asphalt_Ribbon"]["V"]); RT=np.array(d["GE118_LeipzigerStr_Asphalt_Ribbon"]["T"]); RM=np.array(d["GE118_LeipzigerStr_Asphalt_Ribbon"]["M"])
cell=500.0
H={}
for ti in range(len(RT)):
    p=RV[RT[ti]][:,:2]
    x0,y0=p.min(0); x1,y1=p.max(0)
    for i in range(int(x0//cell), int(x1//cell)+1):
        for j in range(int(y0//cell), int(y1//cell)+1):
            H.setdefault((i,j),[]).append(ti)
def inside(x,y):
    res=[]
    for ti in H.get((int(x//cell),int(y//cell)),[]):
        a,b,c=RV[RT[ti]]
        den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-9: continue
        u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den
        v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den
        w=1-u-v
        if u<-1e-6 or v<-1e-6 or w<-1e-6: continue
        res.append((u*a[2]+v*b[2]+w*c[2], int(RM[ti])))
    return res
ism=json.load(open(r"D:\SektorC\Scripts\ge130\ism_near.json"))
hits={}
for k,lst in ism.items():
    hh=[]
    for (i,x,y,z,sx,sy,sz) in lst:
        r=inside(x,y)
        if r:
            z_r=max(q[0] for q in r); m=max(r)[1]
            hh.append((i,x,y,z,round(z_r,1),m,sx))
    if hh:
        hits[k]=hh
        from collections import Counter
        print(k, "in ribbon", len(hh), "of near", len(lst), Counter(h[5] for h in hh))
json.dump(hits, open(r"D:\SektorC\Scripts\ge130\ism_inribbon.json","w"))

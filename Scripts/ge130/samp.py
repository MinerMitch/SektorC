
import json, numpy as np
d = json.load(open(r"D:\SektorC\Scripts\ge130\roadverts.json"))
RV=np.array(d["GE118_LeipzigerStr_Asphalt_Ribbon"]["V"]); RT=np.array(d["GE118_LeipzigerStr_Asphalt_Ribbon"]["T"]); RM=np.array(d["GE118_LeipzigerStr_Asphalt_Ribbon"]["M"])
pts=[]
rng=np.random.default_rng(1)
for ti in range(len(RT)):
    p=RV[RT[ti]]
    for k in range(6):
        a,b=rng.random(2)
        if a+b>1: a,b=1-a,1-b
        c=p[0]+a*(p[1]-p[0])+b*(p[2]-p[0])
        pts.append((int(RM[ti]), round(float(c[0]),1), round(float(c[1]),1), round(float(c[2]),1)))
json.dump(pts, open(r"D:\SektorC\Scripts\ge130\samplepts.json","w"))
print(len(pts), RV[:,0].min(), RV[:,0].max(), RV[:,1].min(), RV[:,1].max())

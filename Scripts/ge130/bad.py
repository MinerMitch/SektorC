
import json
from collections import Counter
bad=json.load(open(r"D:\SektorC\Scripts\ge130\badtop.json"))
c=Counter()
for m,x,y,zt,zr,lb in bad:
    if lb.startswith("GE117_SM_Borna"): continue
    c[(m,lb)]+=1
print(c)
for m,x,y,zt,zr,lb in bad:
    if m in (0,1,2) and ("Gelaende" in lb or "Strassen" in lb or "CRO" in lb):
        print(m,x,y,zt,zr,lb)
tb=[b for b in bad if "Gelaende" in b[5]]
print("terrain on ribbon", len(tb), "dz range", min(b[3]-b[4] for b in tb), max(b[3]-b[4] for b in tb))
xs=[b[1] for b in tb]; print("x range", min(xs), max(xs))

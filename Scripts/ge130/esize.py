
import json, numpy as np
d = json.load(open(r"D:\SektorC\Scripts\ge130\roadverts.json"))
CV=np.array(d["CRO_NWO_Roads_Overlay"]["V"]); CT=np.array(d["CRO_NWO_Roads_Overlay"]["T"])
p=CV[CT]
e=np.maximum.reduce([np.linalg.norm(p[:,0]-p[:,1],axis=1),np.linalg.norm(p[:,1]-p[:,2],axis=1),np.linalg.norm(p[:,2]-p[:,0],axis=1)])
print("edge percentiles cm", np.percentile(e,[50,90,99,100]))
plan=json.load(open(r"D:\SektorC\Scripts\ge130\plan.json"))
dele=np.array(plan["del"]["CRO_NWO_Roads_Overlay"])
print("deleted edge pct", np.percentile(e[dele],[50,90,99,100]))
np.savez(r"D:\SektorC\Scripts\ge130\roadverts.npz", **{k+"_"+f: np.array(o[f]) for k,o in d.items() for f in ["V","T","M"]})
print("npz ok")

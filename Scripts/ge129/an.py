
import json
log=json.load(open("D:/SektorC/Scripts/ge129/pie_log.json"))
for r in log[::3]:
    print(r["t"], r.get("BP_Auto_Salzstrasse37"), r.get("BP_SektorC_Offroad_Salzstrasse37"))
print("MAX z", max(r["BP_SektorC_Offroad_Salzstrasse37"][2] for r in log if "BP_SektorC_Offroad_Salzstrasse37" in r), max(r["BP_Auto_Salzstrasse37"][2] for r in log if "BP_Auto_Salzstrasse37" in r))
for k in sorted(k for k in log[-1] if "TrafficVeh" in k):
    print(k, [(r["t"], r[k][0], r[k][1], r[k][2], r[k][4]) for r in log[::12] if k in r])

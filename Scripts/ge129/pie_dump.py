
import unreal, builtins, json
log = builtins._ge129_log
print("samples", len(log), "in_pie", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
json.dump(log, open("D:/SektorC/Scripts/ge129/pie_log.json","w"))
def near(t):
    return min(log, key=lambda r: abs(r["t"]-t))
for t in (0,1,2,4,8,15,30,45):
    r=near(t)
    print("t", r["t"], {k:v for k,v in r.items() if k.startswith("BP_")})
r0=near(0.5); rl=log[-1]
from collections import defaultdict
lanes=defaultdict(list)
for k,v in rl.items():
    if "TrafficVeh" in k:
        a=r0.get(k)
        moved = ((v[0]-a[0])**2+(v[1]-a[1])**2)**0.5/100 if a else None
        lanes[v[3]].append((k[-2:], round(moved,1) if moved is not None else None, (v[5]-a[5])/100 if a and v[5] is not None else None))
print("t0", r0["t"], "tlast", rl["t"])
for l,vs in lanes.items(): print(l, vs)

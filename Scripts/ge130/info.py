
import json, numpy as np
from collections import Counter
d = json.load(open(r"D:\SektorC\Scripts\ge130\roadverts.json"))
for k,o in d.items():
    print(k, o["mesh"], "V", len(o["V"]), "T", len(o["T"]), o["names"], Counter(o["M"]) if isinstance(o["M"], list) else o["M"], "loc", o["actor_loc"], o["actor_rot"], o["scale"])
plan=json.load(open(r"D:\SektorC\Scripts\ge130\plan.json"))
print("del", {k: len(v) for k,v in plan["del"].items()})
print("terr", {k: len(v) for k,v in plan["terr"].items()})

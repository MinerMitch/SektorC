import json
d=json.load(open(r"D:/SektorC/Scripts/ge131/ismscan.json"))
for k,v in d.items():
    if any(s in k for s in ("CenterDashes","Crosswalks","Gullydeckel","Asphaltflicken","Grass")): continue
    for h in v: print(k.split("|")[0], h)

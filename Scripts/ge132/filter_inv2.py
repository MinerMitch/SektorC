import json
inv = json.load(open("D:/SektorC/Scripts/ge132/road_inventory.json"))
cats = {"A4": [], "A72": [], "Kreuz_Ramp": [], "Leipziger": [], "CRO_Other": []}
for m in inv:
    if m["class"] != "StaticMeshActor": continue
    lbl = m["label"]
    low = (lbl + " " + m["mesh"]).lower()
    if any(k in low for k in ("schild", "gantry", "sign", "lamp", "laterne", "ampel", "tree", "bush", "haus", "gebaeude", "bldg", "car", "parked", "fence", "wall", "mauer")):
        continue
    if "a4" in low or "sachsenring" in low:
        cats["A4"].append(m)
    elif "a72" in low:
        cats["A72"].append(m)
    elif any(k in low for k in ("kreuz", "ramp", "auffahrt", "abfahrt", "autobahn", "motorway")):
        cats["Kreuz_Ramp"].append(m)
    elif "leipzig" in low and m["max"][1] > -500000:
        cats["Leipziger"].append(m)
    elif any(k in low for k in ("cro_", "strassen_", "ge126", "ge129", "ge130", "ge131")):
        cats["CRO_Other"].append(m)

for cat, lst in cats.items():
    print(f"=== {cat} ({len(lst)}) ===")
    for m in sorted(lst, key=lambda r: r["label"]):
        ms = [x.split("/")[-1].split(".")[0] for x in m["mats"]]
        mesh = m["mesh"].split("/")[-1].split(".")[0]
        print(f"  {m['label']:48s} | H={int(m['hidden'])} | x=[{m['min'][0]:8.0f}..{m['max'][0]:8.0f}] y=[{m['min'][1]:8.0f}..{m['max'][1]:8.0f}] z=[{m['min'][2]:5.0f}..{m['max'][2]:5.0f}] | {mesh} | {ms}")

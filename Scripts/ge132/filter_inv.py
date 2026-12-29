import json
inv = json.load(open("D:/SektorC/Scripts/ge132/road_inventory.json"))
rows = []
for m in inv:
    low = m["label"].lower()
    if any(low.startswith(s) for s in ("ampel_", "hism_", "sc_cam_", "bp_")):
        continue
    if m["class"] != "StaticMeshActor":
        continue
    if any(k in (low + " " + m["mesh"].lower()) for k in ("a4", "a72", "autobahn", "kreuz", "leipzig", "ramp", "b95", "motorway", "road", "strass", "brueck", "bridge", "as_", "chemnitz", "sachsenring", "cro_")):
        rows.append(m)
print("Filtered road/autobahn/bridge StaticMeshActors:", len(rows))
for m in sorted(rows, key=lambda r: r["label"]):
    ms = [x.split("/")[-1].split(".")[0] for x in m["mats"]]
    mesh = m["mesh"].split("/")[-1].split(".")[0]
    print(f"{m['label']:45s} | hid={str(m['hidden'])[0]} | x=[{m['min'][0]:8.0f}..{m['max'][0]:8.0f}] y=[{m['min'][1]:8.0f}..{m['max'][1]:8.0f}] z=[{m['min'][2]:5.0f}..{m['max'][2]:5.0f}] | {mesh} | {ms}")

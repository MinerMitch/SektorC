src = open("D:/SektorC/Scripts/ge132/build_osm_roads.py", "r", encoding="utf-8").read()
old = """    # Outer guardrails (solid 3D ribbon 85cm tall, 20cm thick, outside road edge +35cm)
    if add_guardrails:
        gw = 20.0
        gh = 85.0
        for side in (-1.0, 1.0):
            off = side * (half_w + 35.0)
            for i in range(n - 1):
                x0, y0, z0 = pts[i]; z0 += z_bias"""

new = """    # Outer guardrails: only on bridge edges (keeps ALL ramp merges/diverges 100% open & drivable!)
    if add_guardrails:
        gw = 20.0
        gh = 85.0
        for side in (-1.0, 1.0):
            off = side * (half_w + 35.0)
            for i in range(n - 1):
                if not (bridge_mask[i] or bridge_mask[i+1]):
                    continue
                x0, y0, z0 = pts[i]; z0 += z_bias"""

assert old in src, "Patch target not found!"
open("D:/SektorC/Scripts/ge132/build_osm_roads.py", "w", encoding="utf-8").write(src.replace(old, new, 1))
print("PATCHED build_osm_roads.py")

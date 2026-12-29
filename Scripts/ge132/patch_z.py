s = open("D:/SektorC/Scripts/ge132/build_osm_roads.py", "r", encoding="utf-8").read()
old = """    for _ in range(passes):
        nz = [pts[0][2]]
        for i in range(1, len(pts) - 1):
            nz.append(0.25 * pts[i-1][2] + 0.5 * pts[i][2] + 0.25 * pts[i+1][2])
        nz.append(pts[-1][2])
        for i in range(len(pts)):
            pts[i][2] = nz[i]
    return pts"""

new = """    raw_z = [p[2] for p in pts]
    for _ in range(passes):
        nz = [pts[0][2]]
        for i in range(1, len(pts) - 1):
            nz.append(0.25 * pts[i-1][2] + 0.5 * pts[i][2] + 0.25 * pts[i+1][2])
        nz.append(pts[-1][2])
        for i in range(len(pts)):
            pts[i][2] = max(nz[i], raw_z[i] + 25.0)
    return pts"""

assert old in s, "fill_and_smooth_z patch target not found"
s = s.replace(old, new, 1)
# Also bump base road clearance from +45.0 to +65.0cm so local terrain bumps never poke through!
s = s.replace("+ 45.0", "+ 65.0")
open("D:/SektorC/Scripts/ge132/build_osm_roads.py", "w", encoding="utf-8").write(s)
print("PATCHED terrain clearance in build_osm_roads.py")

import unreal, json, math

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
osm = json.load(open("D:/SektorC/Scripts/ge132/osm_projected_ue.json"))

def trace_stack(x, y, max_hits=5):
    hits = []
    z0 = 60000.0
    for _ in range(max_hits):
        h = unreal.SystemLibrary.line_trace_single(
            w, unreal.Vector(x, y, z0), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.ECC_VISIBILITY, True, [],
            unreal.DrawDebugTrace.NONE, True
        )
        if not h: break
        t = h.to_tuple()
        if not t[0]: break
        z = round(t[4].z, 1)
        a = t[9]
        lbl = a.get_actor_label() if a else "?"
        mat = ""
        try:
            c = t[10]
            if c:
                m = c.get_material(0)
                mat = m.get_name() if m else "None"
        except Exception:
            pass
        hits.append([z, lbl, mat])
        z0 = z - 3.0
    return hits

def sample_ways(ways, step_cm=10000.0, xmin=-1e9, xmax=1e9, ymin=-1e9, ymax=1e9):
    pts = []
    for rw in ways:
        wp = rw["pts"]
        for i in range(len(wp)-1):
            ax, ay = wp[i]; bx, by = wp[i+1]
            L = math.hypot(bx-ax, by-ay)
            n = max(1, int(L / step_cm))
            for k in range(n):
                t = k / n
                x, y = ax+(bx-ax)*t, ay+(by-ay)*t
                if xmin <= x <= xmax and ymin <= y <= ymax:
                    pts.append((round(x,0), round(y,0), rw["id"], rw["hw"], rw["bridge"], rw["layer"]))
    # dedup on 25m grid
    seen = set()
    out = []
    for p in pts:
        key = (int(p[0]//2500), int(p[1]//2500))
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out

# 1. Sample A4 across map (-720000..+220000)
a4_pts = sample_ways(osm["A4"], 8000.0, -720000, 220000, -350000, 100000)
a4_res = []
a4_actors = {}
a4_mats = {}
for x, y, wid, hw, br, lay in a4_pts:
    st = trace_stack(x, y, 4)
    a4_res.append({"x": x, "y": y, "br": br, "lay": lay, "hits": st})
    if st:
        a4_actors[st[0][1]] = a4_actors.get(st[0][1], 0) + 1
        a4_mats[st[0][2]] = a4_mats.get(st[0][2], 0) + 1

print("=== A4 OSM SURFACE AUDIT ===", len(a4_pts), "samples")
print("  Top Actors:", sorted(a4_actors.items(), key=lambda x: -x[1])[:12])
print("  Top Mats:  ", sorted(a4_mats.items(), key=lambda x: -x[1])[:12])
# Print X-ranges per top actor on A4
by_a = {}
for r in a4_res:
    top = r["hits"][0][1] if r["hits"] else "VOID"
    by_a.setdefault(top, []).append((r["x"], r["y"], r["hits"][0][0] if r["hits"] else 0))
for k, v in sorted(by_a.items(), key=lambda x: -len(x[1]))[:12]:
    xs = [p[0] for p in v]; ys = [p[1] for p in v]; zs = [p[2] for p in v]
    print(f"    {k:44s} ({len(v):3d} pts): X=[{min(xs):8.0f}..{max(xs):8.0f}] Y=[{min(ys):8.0f}..{max(ys):8.0f}] Z=[{min(zs):5.0f}..{max(zs):5.0f}]")

# 2. Sample Kreuz motorway_link
kx, ky = -504719, -104756
kr_pts = sample_ways(osm["motorway_link"], 4000.0, kx-70000, kx+70000, ky-70000, ky+70000)
kr_actors = {}
kr_res = []
for x, y, wid, hw, br, lay in kr_pts:
    st = trace_stack(x, y, 4)
    kr_res.append({"x": x, "y": y, "wid": wid, "br": br, "lay": lay, "hits": st})
    top = st[0][1] if st else "VOID"
    kr_actors[top] = kr_actors.get(top, 0) + 1
print("=== KREUZ A4/A72 RAMPS AUDIT ===", len(kr_pts), "samples")
for k, v in sorted(kr_actors.items(), key=lambda x: -x[1])[:12]:
    print(f"    {k:44s}: {v}")

# 3. Sample AS Chemnitz-Mitte motorway_link
mx, my = -319791, -189521
mi_pts = sample_ways(osm["motorway_link"], 4000.0, mx-60000, mx+60000, my-60000, my+60000)
mi_actors = {}
mi_res = []
for x, y, wid, hw, br, lay in mi_pts:
    st = trace_stack(x, y, 4)
    mi_res.append({"x": x, "y": y, "wid": wid, "br": br, "lay": lay, "hits": st})
    top = st[0][1] if st else "VOID"
    mi_actors[top] = mi_actors.get(top, 0) + 1
print("=== AS CHEMNITZ-MITTE RAMPS AUDIT ===", len(mi_pts), "samples")
for k, v in sorted(mi_actors.items(), key=lambda x: -x[1])[:12]:
    print(f"    {k:44s}: {v}")

# 4. Sample Leipziger Str (from Salzstr to Roehrsdorf/A72)
lp_pts = sample_ways(osm["Leipziger"], 5000.0, -480000, -45000, -280000, 30000)
lp_actors = {}
lp_res = []
for x, y, wid, hw, br, lay in lp_pts:
    st = trace_stack(x, y, 4)
    lp_res.append({"x": x, "y": y, "wid": wid, "hw": hw, "br": br, "lay": lay, "hits": st})
    top = st[0][1] if st else "VOID"
    lp_actors[top] = lp_actors.get(top, 0) + 1
print("=== LEIPZIGER STR AUDIT ===", len(lp_pts), "samples")
for k, v in sorted(lp_actors.items(), key=lambda x: -x[1])[:15]:
    print(f"    {k:44s}: {v}")

json.dump({"a4": a4_res, "kreuz": kr_res, "mitte": mi_res, "leipziger": lp_res}, open("D:/SektorC/Scripts/ge132/osm_audit_before.json", "w"))

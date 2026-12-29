
import unreal, json, re, os

out = {
    "world_name": "",
    "world_settings": {},
    "blockers": [],
    "nwo_meshes": [],
    "nwo_actors": [],
    "landscape_bounds": None,
    "terrain_actor_bounds": {},
    "traces": [],
    "border_stats": {},
    "border_samples": {"north": [], "west": [], "east": []}
}

world = unreal.EditorLevelLibrary.get_editor_world()
out["world_name"] = world.get_name()

ws = world.get_world_settings()
for prop in ["kill_z", "enable_world_bounds_checks", "global_gravity_z"]:
    try:
        out["world_settings"][prop] = ws.get_editor_property(prop)
    except Exception as e:
        out["world_settings"][prop] = str(e)

all_actors = unreal.EditorLevelLibrary.get_all_level_actors()
name_pat = re.compile(r"(grenz|border|wall|barrier|limit|bound|invisible|block|kill|rand|sperr|clamp)", re.I)

landscape_actor = None
terrain_actors = {}

for a in all_actors:
    cls = a.get_class().get_name()
    lbl = a.get_actor_label()
    nm = a.get_name()
    loc = a.get_actor_location()
    origin, extent = a.get_actor_bounds(False)
    hidden = False
    try:
        hidden = bool(a.is_hidden_ed() or a.get_editor_property("hidden"))
    except Exception:
        pass

    if lbl == "SC_Landscape_Schlossberg" or cls == "Landscape":
        if landscape_actor is None or lbl == "SC_Landscape_Schlossberg":
            landscape_actor = a
            out["landscape_bounds"] = {
                "label": lbl, "class": cls,
                "origin": [origin.x, origin.y, origin.z],
                "extent": [extent.x, extent.y, extent.z],
                "min": [origin.x - extent.x, origin.y - extent.y, origin.z - extent.z],
                "max": [origin.x + extent.x, origin.y + extent.y, origin.z + extent.z],
            }

    if lbl.startswith("SM_Gelaende_") or "Gelaende_" in lbl:
        terrain_actors[lbl] = {
            "label": lbl, "class": cls,
            "min": [origin.x - extent.x, origin.y - extent.y, origin.z - extent.z],
            "max": [origin.x + extent.x, origin.y + extent.y, origin.z + extent.z],
            "origin": [origin.x, origin.y, origin.z],
            "extent": [extent.x, extent.y, extent.z],
        }

    is_blocker_cls = cls in ("BlockingVolume", "Brush", "TriggerBox", "KillZVolume", "PainCausingVolume")
    is_name_match = bool(name_pat.search(lbl) or name_pat.search(nm))
    is_hidden_mesh = (cls == "StaticMeshActor" and hidden)

    if is_blocker_cls or is_name_match or is_hidden_mesh:
        # Check collision enabled
        comp_info = []
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            try:
                ce = str(c.get_collision_enabled())
                cp = str(c.get_collision_profile_name())
                hig = bool(c.get_editor_property("hidden_in_game"))
                comp_info.append({"name": c.get_name(), "cls": c.get_class().get_name(), "ce": ce, "cp": cp, "hig": hig})
            except Exception:
                pass
        # Filter out non-colliding distant stuff unless class is BlockingVolume or name matches
        if is_blocker_cls or is_name_match or any("NoCollision" not in ci["ce"] for ci in comp_info):
            out["blockers"].append({
                "label": lbl, "name": nm, "class": cls,
                "folder": str(a.get_folder_path()),
                "loc": [round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)],
                "min": [round(origin.x - extent.x, 1), round(origin.y - extent.y, 1), round(origin.z - extent.z, 1)],
                "max": [round(origin.x + extent.x, 1), round(origin.y + extent.y, 1), round(origin.z + extent.z, 1)],
                "hidden": hidden,
                "comps": comp_info[:4],
            })

    # Check NWO actors
    folder = str(a.get_folder_path())
    if "Erweiterung_NWO" in folder or lbl.startswith("NWO_") or "Lulatsch" in lbl or "HKW_Nord" in lbl:
        if cls == "StaticMeshActor":
            smc = a.static_mesh_component
            sm = smc.static_mesh if smc else None
            out["nwo_actors"].append({
                "label": lbl, "folder": folder,
                "mesh": sm.get_path_name() if sm else None,
                "cp": str(smc.get_collision_profile_name()) if smc else None,
                "ce": str(smc.get_collision_enabled()) if smc else None,
                "min": [round(origin.x - extent.x, 1), round(origin.y - extent.y, 1), round(origin.z - extent.z, 1)],
                "max": [round(origin.x + extent.x, 1), round(origin.y + extent.y, 1), round(origin.z + extent.z, 1)],
            })

out["terrain_actor_bounds"] = terrain_actors

# Inspect all StaticMeshes under /Game/SektorC/Map/Erweiterung_NWO/Meshes/
mesh_assets = unreal.EditorAssetLibrary.list_assets("/Game/SektorC/Map/Erweiterung_NWO/Meshes", recursive=True)
for ap in sorted(mesh_assets):
    obj = unreal.EditorAssetLibrary.load_asset(ap)
    if isinstance(obj, unreal.StaticMesh):
        simple_cnt = -1
        try:
            simple_cnt = unreal.EditorStaticMeshLibrary.get_simple_collision_count(obj)
        except Exception:
            try:
                simple_cnt = unreal.StaticMeshEditorSubsystem().get_simple_collision_count(obj)
            except Exception:
                pass
        bs = obj.get_editor_property("body_setup")
        ctf = str(bs.get_editor_property("collision_trace_flag")) if bs else "None"
        agg_info = ""
        if bs:
            try:
                ag = bs.get_editor_property("agg_geom")
                agg_info = f"box={len(ag.box_elems)},sphere={len(ag.sphere_elems)},sphyl={len(ag.sphyl_elems)},convex={len(ag.convex_elems)}"
            except Exception as e:
                agg_info = str(e)
        b = obj.get_bounding_box()
        out["nwo_meshes"].append({
            "path": ap,
            "simple_count": simple_cnt,
            "ctf": ctf,
            "agg": agg_info,
            "min": [round(b.min.x, 1), round(b.min.y, 1), round(b.min.z, 1)],
            "max": [round(b.max.x, 1), round(b.max.y, 1), round(b.max.z, 1)],
        })

# Helper for vertical line trace returning hits
def trace_z(x, y, z_top=50000.0, z_bot=-20000.0, ignore=None):
    hits = unreal.SystemLibrary.line_trace_multi(
        world,
        unreal.Vector(x, y, z_top),
        unreal.Vector(x, y, z_bot),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, # Visibility
        True,
        ignore or [],
        unreal.DrawDebugTrace.NONE,
        True
    )
    res = []
    if hits:
        for h in hits:
            d = h.to_tuple()
            # blocking_hit, initial_overlap, time, distance, location, impact_point, normal, impact_normal, phys_mat, hit_actor, hit_component, ...
            act = d[9]
            comp = d[10]
            imp = d[5]
            res.append((imp.z, act.get_actor_label() if act else "None", act.get_class().get_name() if act else "None", comp.get_name() if comp else "None"))
    return res

def get_ground_z(x, y):
    hits = trace_z(x, y)
    for z, lbl, cls, cname in hits:
        if cls == "Landscape" or "Gelaende" in lbl or "Strassen" in lbl or "Landscape" in lbl:
            return z, lbl
    if hits:
        return hits[-1][0], hits[-1][1]
    return None, None

# Horizontal traces across West, East, North borders
lb = out["landscape_bounds"]
if lb:
    xmin, ymin = lb["min"][0], lb["min"][1]
    xmax, ymax = lb["max"][0], lb["max"][1]
    xmid = 0.5 * (xmin + xmax)
    ymid = 0.5 * (ymin + ymax)

    # Determine which Y is North vs South by checking terrain_actor_bounds!
    # We'll test all 4 sides (+X, -X, +Y, -Y) at 3 offsets each
    sides = [
        ("X_min_West",  [(xmin + 5000, ymid + dy, xmin - 15000, ymid + dy) for dy in (-20000, 0, 20000)]),
        ("X_max_Ost",   [(xmax - 5000, ymid + dy, xmax + 15000, ymid + dy) for dy in (-20000, 0, 20000)]),
        ("Y_min_Side",  [(xmid + dx, ymin + 5000, xmid + dx, ymin - 15000) for dx in (-20000, 0, 20000)]),
        ("Y_max_Side",  [(xmid + dx, ymax - 5000, xmid + dx, ymax + 15000) for dx in (-20000, 0, 20000)]),
    ]
    for sname, segs in sides:
        for idx, (x0, y0, x1, y1) in enumerate(segs):
            gz0, gl0 = get_ground_z(x0, y0)
            gz1, gl1 = get_ground_z(x1, y1)
            if gz0 is None:
                gz0 = 30000.0
            for label_h, dz, rad in [("player_90cm", 90.0, 34.0), ("car_60cm", 60.0, 45.0)]:
                # Use sphere trace along segment with both start & end elevated by dz
                z_start = gz0 + dz
                z_end = (gz1 if gz1 is not None else gz0) + dz
                hit = unreal.SystemLibrary.sphere_trace_single(
                    world,
                    unreal.Vector(x0, y0, z_start),
                    unreal.Vector(x1, y1, z_end),
                    rad,
                    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                    False, # test simple collision first!
                    [],
                    unreal.DrawDebugTrace.NONE,
                    True
                )
                hit_info = None
                if hit:
                    d = hit.to_tuple()
                    if d[0]: # blocking_hit
                        act = d[9]
                        comp = d[10]
                        imp = d[5]
                        hit_info = {
                            "actor": act.get_actor_label() if act else "None",
                            "class": act.get_class().get_name() if act else "None",
                            "comp": comp.get_name() if comp else "None",
                            "impact": [round(imp.x, 1), round(imp.y, 1), round(imp.z, 1)],
                            "dist": round(d[3], 1),
                        }
                out["traces"].append({
                    "side": sname, "idx": idx, "mode": label_h,
                    "start": [round(x0,1), round(y0,1), round(z_start,1)],
                    "end": [round(x1,1), round(y1,1), round(z_end,1)],
                    "hit_simple": hit_info
                })

    # Sample border heights every 10m (1000 cm) along X_min, X_max, Y_min, Y_max
    # Core side = 150 cm inside landscape, Expansion side = 150 cm outside landscape
    def sample_edge(name, coords_fn, count):
        diffs = []
        samples = []
        for i in range(count):
            (cx, cy), (ex, ey) = coords_fn(i)
            chits = trace_z(cx, cy)
            ehits = trace_z(ex, ey)
            cz = None
            for z, lbl, cls, _ in chits:
                if cls == "Landscape" or lbl == "SC_Landscape_Schlossberg":
                    cz = z
                    break
            ez_gel = None
            ez_str = None
            for z, lbl, cls, _ in ehits:
                if "Gelaende" in lbl and ez_gel is None:
                    ez_gel = z
                if "Strassen" in lbl and ez_str is None:
                    ez_str = z
            if cz is not None and ez_gel is not None:
                diff = ez_gel - cz
                diffs.append(abs(diff))
                samples.append({"c": [round(cx,1), round(cy,1)], "cz": round(cz,2), "ez_gel": round(ez_gel,2), "ez_str": round(ez_str,2) if ez_str is not None else None, "diff": round(diff,2)})
        if diffs:
            out["border_stats"][name] = {
                "count": len(diffs),
                "mean_abs_cm": round(sum(diffs)/len(diffs), 2),
                "max_abs_cm": round(max(diffs), 2),
                "p95_abs_cm": round(sorted(diffs)[int(0.95*len(diffs))], 2),
            }
        else:
            out["border_stats"][name] = {"count": 0}
        return samples

    step = 2000.0 # 20m for quick diag (we'll do 2-5m for exact export)
    nx = int((xmax - xmin) / step)
    ny = int((ymax - ymin) / step)
    sample_edge("X_min", lambda i: ((xmin + 150, ymin + i*step), (xmin - 150, ymin + i*step)), ny)
    sample_edge("X_max", lambda i: ((xmax - 150, ymin + i*step), (xmax + 150, ymin + i*step)), ny)
    sample_edge("Y_min", lambda i: ((xmin + i*step, ymin + 150), (xmin + i*step, ymin - 150)), nx)
    sample_edge("Y_max", lambda i: ((xmin + i*step, ymax - 150), (xmin + i*step, ymax + 150)), nx)

os.makedirs(r"D:\SektorC\Assets\Erweiterung_NWO", exist_ok=True)
with open(r"D:\SektorC\Assets\Erweiterung_NWO\ge79_diag.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)

print("=== DIAG SUMMARY ===")
print("World:", out["world_name"], "Settings:", out["world_settings"])
print("Landscape bounds:", out["landscape_bounds"])
print("Terrain actors:", list(out["terrain_actor_bounds"].keys()))
print("Blockers found:", len(out["blockers"]))
for b in out["blockers"][:25]:
    print("  BLOCKER:", b["label"], b["class"], "folder=", b["folder"], "hidden=", b["hidden"], "min=", b["min"], "max=", b["max"], "comps=", [(c["cls"], c["ce"], c["cp"]) for c in b["comps"]])
print("NWO Meshes:", len(out["nwo_meshes"]))
for m in out["nwo_meshes"]:
    print("  MESH:", m["path"].split("/")[-1], "simple=", m["simple_count"], "ctf=", m["ctf"], "agg=", m["agg"])
print("Traces (hits only):")
for t in out["traces"]:
    if t["hit_simple"]:
        print("  HIT:", t["side"], t["idx"], t["mode"], "->", t["hit_simple"])
print("Border height stats:", json.dumps(out["border_stats"]))

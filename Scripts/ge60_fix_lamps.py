import math, time, json, os
import unreal

t0 = time.time()
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = actor_sub.get_all_level_actors()

# Exact local light-head offsets (cm) from GLB RQ_Leuchte_Licht / RQ_Opalglas bounds (10 cm below emitter)
LOCAL_HEAD_OFFSETS = {
    "HISM_SM_Strassenlaterne":                    unreal.Vector(250.0, 0.0, 778.0),
    "HISM_SM_Strassenlaterne_Kuechwald":          unreal.Vector(120.0, 0.0, 462.0),
    "HISM_SM_Strassenlaterne_Salzstrasse":        unreal.Vector(133.0, 0.0, 714.0),
    "HISM_SM_Strassenlaterne_Salzstrasse_Ausleger": unreal.Vector(222.0, 0.0, 844.0),
    "HISM_SM_Strassenlaterne_Schlossstrasse":     unreal.Vector(95.0,  0.0, 668.0),
}
ARM_LENGTHS = {k: v.x for k, v in LOCAL_HEAD_OFFSETS.items()}

lamp_hisims = []
ignore_actors = []
tree_positions = []

for a in actors:
    lbl = a.get_actor_label()
    low = lbl.lower()
    if "laterne" in low:
        lamp_hisims.append(a)
        ignore_actors.append(a)
    elif any(k in low for k in ["schild", "ampel", "baum", "tree", "foliage", "pcg", "auto", "vehicle", "camera", "informant", "npc", "player", "char", "markierung", "details_rinnen", "glas"]):
        ignore_actors.append(a)
        if any(k in low for k in ["baum", "tree", "birke", "linde", "eiche", "fichte", "ahorn", "buche", "kiefer", "tanne", "weide", "kastanie"]):
            for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
                for ti in range(c.get_instance_count()):
                    tt = c.get_instance_transform(ti, world_space=True)
                    tree_positions.append((tt.translation.x, tt.translation.y))

# Also load baeume_instanzen_ue5.csv if tree_positions is empty
if not tree_positions:
    tree_csv = r"D:\SektorC\Assets\01_Landscape_und_Setup\02_Vegetation_Instanzen\baeume_instanzen_ue5.csv"
    if os.path.exists(tree_csv):
        with open(tree_csv, encoding="utf-8") as f:
            hdr = f.readline()
            for line in f:
                parts = line.strip().split(",")
                if len(parts) >= 3:
                    try:
                        tree_positions.append((float(parts[0]), float(parts[1])))
                    except ValueError:
                        try:
                            tree_positions.append((float(parts[1]), float(parts[2])))
                        except ValueError:
                            pass

# Spatial hash for fast tree lookup (cell size 500 cm)
CELL = 500.0
tree_grid = {}
for tx, ty in tree_positions:
    key = (int(math.floor(tx / CELL)), int(math.floor(ty / CELL)))
    tree_grid.setdefault(key, []).append((tx, ty))

print(f"Loaded {len(tree_positions)} tree trunk positions into spatial hash.")

def clear_of_trees(x, y, min_dist):
    cx, cy = int(math.floor(x / CELL)), int(math.floor(y / CELL))
    md2 = min_dist * min_dist
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for tx, ty in tree_grid.get((cx + dx, cy + dy), ()):
                if (tx - x) ** 2 + (ty - y) ** 2 < md2:
                    return False
    return True

def classify_actor(a):
    if not a:
        return "NONE"
    lbl = a.get_actor_label()
    if lbl == "SM_Strassen_Fahrbahn_v6":
        return "FAHRBAHN"
    if lbl == "SM_Strassen_Buergersteige_v6":
        return "BUERGERSTEIG"
    if "Gebaeude" in lbl or "Landmark" in lbl:
        return "GEBAEUDE"
    if "Landscape" in lbl:
        return "LANDSCAPE"
    return "OTHER:" + lbl

def trace_column(x, y, z_ref):
    start = unreal.Vector(x, y, z_ref + 2500.0)
    end = unreal.Vector(x, y, z_ref - 1500.0)
    hits = unreal.SystemLibrary.line_trace_multi(
        world, start, end,
        unreal.TraceTypeQuery.ECC_VISIBILITY,
        True, ignore_actors,
        unreal.DrawDebugTrace.NONE, True
    )
    if not hits:
        return "NONE", z_ref
    cats = []
    for h in hits:
        b = h.to_tuple()
        cats.append((classify_actor(b[9]), float(b[5].z)))
    cat_set = [c[0] for c in cats]
    if "GEBAEUDE" in cat_set:
        non_bld = [z for c, z in cats if c in ("BUERGERSTEIG", "FAHRBAHN", "LANDSCAPE")]
        return "GEBAEUDE", (max(non_bld) if non_bld else cats[0][1])
    if "FAHRBAHN" in cat_set:
        fb_z = max(z for c, z in cats if c == "FAHRBAHN")
        bs_zs = [z for c, z in cats if c == "BUERGERSTEIG"]
        if bs_zs and max(bs_zs) > fb_z + 2.0:
            return "BUERGERSTEIG", max(bs_zs)
        return "FAHRBAHN", fb_z
    if "BUERGERSTEIG" in cat_set:
        return "BUERGERSTEIG", max(z for c, z in cats if c == "BUERGERSTEIG")
    if "LANDSCAPE" in cat_set:
        return "LANDSCAPE", max(z for c, z in cats if c == "LANDSCAPE")
    return cats[0][0], cats[0][1]

ANG8 = [i * (math.pi / 4.0) for i in range(8)]
ANG24 = [i * (2.0 * math.pi / 24.0) for i in range(24)]
ANG36 = [i * (2.0 * math.pi / 36.0) for i in range(36)]

def clear_of_cat(x, y, z_ref, radius, bad_cat):
    for ang in ANG8:
        c, _ = trace_column(x + radius * math.cos(ang), y + radius * math.sin(ang), z_ref)
        if c == bad_cat:
            return False
    return True

def nearest_road_info(x, y, z_ref, max_r=2200.0):
    radii = [35.0, 55.0, 80.0, 110.0, 150.0, 200.0, 260.0, 330.0, 420.0, 520.0, 650.0, 800.0, 1000.0, 1300.0, 1700.0, 2200.0]
    fb_hits = []
    d_min = None
    for r in radii:
        if r > max_r:
            break
        if d_min is not None and r > d_min + 260.0:
            break
        for ang in ANG36:
            dx = r * math.cos(ang)
            dy = r * math.sin(ang)
            c, _ = trace_column(x + dx, y + dy, z_ref)
            if c == "FAHRBAHN":
                if d_min is None:
                    d_min = r
                fb_hits.append((dx, dy, r))
    if not fb_hits:
        return None, None
    wx = sum((dx / r) / (r + 50.0) for dx, dy, r in fb_hits)
    wy = sum((dy / r) / (r + 50.0) for dx, dy, r in fb_hits)
    if math.hypot(wx, wy) < 1e-9:
        return d_min, None
    return d_min, math.degrees(math.atan2(wy, wx))

def angle_diff(a, b):
    return (a - b + 180.0) % 360.0 - 180.0

placed_lamps = []

def clear_of_other_lamps(x, y, min_dist, skip_pos=None):
    md2 = min_dist * min_dist
    for lx, ly in placed_lamps:
        if skip_pos and (lx - skip_pos[0]) ** 2 + (ly - skip_pos[1]) ** 2 < 1.0:
            continue
        if (lx - x) ** 2 + (ly - y) ** 2 < md2:
            return False
    return True

def find_best_position(x, y, z_ref):
    search_radii = [35.0, 55.0, 80.0, 110.0, 150.0, 200.0, 260.0, 330.0, 420.0, 520.0, 650.0, 800.0, 1000.0, 1250.0, 1550.0, 1900.0]
    best_t1 = None  # (score, nx, ny, nz, cat)
    best_t2 = None
    best_t3 = None

    for r in search_radii:
        # Early exit once we already have a great Tier 1 candidate and r is much larger
        if best_t1 is not None and r > best_t1[0] + 150.0:
            break
        for ang in ANG24:
            cx = x + r * math.cos(ang)
            cy = y + r * math.sin(ang)
            cat, gz = trace_column(cx, cy, z_ref)
            if cat not in ("BUERGERSTEIG", "LANDSCAPE"):
                continue
            # Check strict Tier 1 / Tier 2 clearances
            if clear_of_cat(cx, cy, gz, 35.0, "FAHRBAHN") and clear_of_cat(cx, cy, gz, 60.0, "GEBAEUDE"):
                if clear_of_trees(cx, cy, 100.0) and clear_of_other_lamps(cx, cy, 180.0):
                    # Quick check distance to road (prefer ~45-65cm from road edge)
                    # Check if road is within 120cm (close to curb)
                    near_road = not clear_of_cat(cx, cy, gz, 120.0, "FAHRBAHN")
                    score = r + (0.0 if near_road else 80.0)
                    if cat == "BUERGERSTEIG":
                        if best_t1 is None or score < best_t1[0]:
                            best_t1 = (score, cx, cy, gz, cat)
                    else:
                        if best_t2 is None or score < best_t2[0]:
                            best_t2 = (score, cx, cy, gz, cat)
                    continue
            # Tier 3 narrow sidewalk fallback
            if best_t1 is None and best_t2 is None:
                if clear_of_cat(cx, cy, gz, 25.0, "FAHRBAHN") and clear_of_cat(cx, cy, gz, 40.0, "GEBAEUDE"):
                    if clear_of_trees(cx, cy, 60.0):
                        score = r + (0.0 if cat == "BUERGERSTEIG" else 60.0)
                        if best_t3 is None or score < best_t3[0]:
                            best_t3 = (score, cx, cy, gz, cat)

    if best_t1 is not None:
        return best_t1[1], best_t1[2], best_t1[3], best_t1[4], "T1_BUERGERSTEIG"
    if best_t2 is not None:
        return best_t2[1], best_t2[2], best_t2[3], best_t2[4], "T2_LANDSCAPE"
    if best_t3 is not None:
        return best_t3[1], best_t3[2], best_t3[3], best_t3[4], "T3_FALLBACK"
    return x, y, z_ref, "UNCHANGED", "NO_CANDIDATE"

# Process all 285 lamps
stats = {
    "total": 0,
    "moved_from_road": 0,
    "moved_from_bld": 0,
    "moved_too_close_road": 0,
    "moved_too_close_bld": 0,
    "z_snapped": 0,
    "rotated": 0,
    "no_road_nearby": 0,
}
by_actor_stats = {}
lamp_head_rows = []
changes_log = []

for a in lamp_hisims:
    lbl = a.get_actor_label()
    by_actor_stats[lbl] = {"total": 0, "moved": 0, "rotated": 0, "z_snapped": 0}
    local_head = LOCAL_HEAD_OFFSETS.get(lbl, unreal.Vector(150.0, 0.0, 700.0))
    arm_len = ARM_LENGTHS.get(lbl, 150.0)

    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        cnt = c.get_instance_count()
        any_changed = False
        for idx in range(cnt):
            stats["total"] += 1
            by_actor_stats[lbl]["total"] += 1
            wt = c.get_instance_transform(idx, world_space=True)
            ox, oy, oz = wt.translation.x, wt.translation.y, wt.translation.z
            rot = wt.rotation.rotator()
            oyaw = rot.yaw
            scale = wt.scale3d

            cat, gz = trace_column(ox, oy, oz)
            road_ok = clear_of_cat(ox, oy, gz, 25.0, "FAHRBAHN")
            bld_ok = clear_of_cat(ox, oy, gz, 45.0, "GEBAEUDE")

            nx, ny, nz = ox, oy, gz
            moved = False
            reason = ""

            if cat == "FAHRBAHN":
                nx, ny, nz, ncat, tier = find_best_position(ox, oy, oz)
                moved = True
                reason = f"ON_FAHRBAHN->{ncat}({tier})"
                stats["moved_from_road"] += 1
            elif cat == "GEBAEUDE":
                nx, ny, nz, ncat, tier = find_best_position(ox, oy, oz)
                moved = True
                reason = f"IN_GEBAEUDE->{ncat}({tier})"
                stats["moved_from_bld"] += 1
            elif not road_ok:
                nx, ny, nz, ncat, tier = find_best_position(ox, oy, oz)
                moved = True
                reason = f"CLOSE_ROAD->{ncat}({tier})"
                stats["moved_too_close_road"] += 1
            elif not bld_ok:
                nx, ny, nz, ncat, tier = find_best_position(ox, oy, oz)
                moved = True
                reason = f"CLOSE_BLD->{ncat}({tier})"
                stats["moved_too_close_bld"] += 1
            else:
                if abs(oz - gz) > 5.0:
                    nz = gz
                    stats["z_snapped"] += 1
                    by_actor_stats[lbl]["z_snapped"] += 1
                else:
                    nz = oz

            placed_lamps.append((nx, ny))
            if moved:
                by_actor_stats[lbl]["moved"] += 1

            # Determine optimal Yaw toward nearest Fahrbahn
            d_min, target_yaw = nearest_road_info(nx, ny, nz, max_r=2200.0)
            nyaw = oyaw
            rotated = False
            if target_yaw is not None:
                # Verify arm tip does not poke into a building
                chosen_yaw = target_yaw
                for offset_deg in (0.0, 15.0, -15.0, 30.0, -30.0, 45.0, -45.0):
                    test_yaw = target_yaw + offset_deg
                    rad = math.radians(test_yaw)
                    tip_cat, _ = trace_column(nx + arm_len * math.cos(rad), ny + arm_len * math.sin(rad), nz)
                    if tip_cat != "GEBAEUDE":
                        chosen_yaw = test_yaw
                        break
                if abs(angle_diff(chosen_yaw, oyaw)) > 8.0:
                    nyaw = chosen_yaw
                    rotated = True
                    stats["rotated"] += 1
                    by_actor_stats[lbl]["rotated"] += 1
            else:
                stats["no_road_nearby"] += 1

            # Apply transform update if anything changed
            new_wt = wt
            if moved or rotated or abs(nz - oz) > 1.0:
                new_rot = unreal.Rotator(rot.roll, rot.pitch, nyaw)
                new_wt = unreal.Transform(location=unreal.Vector(nx, ny, nz), rotation=new_rot, scale=scale)
                c.update_instance_transform(idx, new_wt, world_space=True, mark_render_state_dirty=True, teleport=True)
                any_changed = True
                changes_log.append({
                    "actor": lbl, "idx": idx, "reason": reason,
                    "dx": round(nx - ox, 1), "dy": round(ny - oy, 1), "dz": round(nz - oz, 1),
                    "old_yaw": round(oyaw, 1), "new_yaw": round(nyaw, 1)
                })

            # Compute updated world light-head position
            wh = new_wt.transform_location(local_head)
            lamp_head_rows.append((wh.x, wh.y, wh.z, lbl))

        if any_changed:
            pass
            if hasattr(c, "build_tree_if_outdated"):
                c.build_tree_if_outdated(False, True)

# Write StreetLampPositions.csv
csv_path = r"D:\SektorC\UnrealProject\SektorC\Content\SektorC\Data\StreetLampPositions.csv"
with open(csv_path, "w", encoding="utf-8") as f:
    f.write("x,y,z,source_actor\n")
    for x, y, z, src in lamp_head_rows:
        f.write(f"{x:.2f},{y:.2f},{z:.2f},{src}\n")

# Sync SektorCDayNightManager
mgrs = [a for a in actors if a.get_class().get_name() == "SektorCDayNightManager"]
mgr_synced = False
if mgrs:
    mgr = mgrs[0]
    vecs = [unreal.Vector(x, y, z) for x, y, z, _ in lamp_head_rows]
    mgr.set_editor_property("StreetLampPositions", vecs)
    mgr_synced = True

dt = time.time() - t0
print(f"FIX DONE in {dt:.2f}s")
print("STATS:", stats)
for k, v in by_actor_stats.items():
    print(f"  {k}: {v}")
print(f"CSV written: {len(lamp_head_rows)} rows -> {csv_path}")
print(f"SektorCDayNightManager synced: {mgr_synced} ({len(lamp_head_rows)} positions)")

with open(r"D:\SektorC\Scripts\ge60_changes_log.json", "w", encoding="utf-8") as f:
    json.dump(changes_log, f, indent=2)

# Save level
saved = level_sub.save_current_level()
print("SAVE_CURRENT_LEVEL:", saved)


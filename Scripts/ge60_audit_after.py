import math, time, json
import unreal

t0 = time.time()
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()

lamp_hisims = []
ignore_actors = []
for a in actors:
    lbl = a.get_actor_label()
    if "laterne" in lbl.lower():
        lamp_hisims.append(a)
        ignore_actors.append(a)
    elif any(k in lbl.lower() for k in ["schild", "ampel", "baum", "tree", "foliage", "pcg", "auto", "vehicle", "camera", "informant", "npc", "player", "char", "markierung", "details_rinnen", "glas"]):
        ignore_actors.append(a)

def classify_actor(a):
    if not a: return "NONE"
    lbl = a.get_actor_label()
    if lbl == "SM_Strassen_Fahrbahn_v6": return "FAHRBAHN"
    if lbl == "SM_Strassen_Buergersteige_v6": return "BUERGERSTEIG"
    if "Gebaeude" in lbl or "Landmark" in lbl: return "GEBAEUDE"
    if "Landscape" in lbl: return "LANDSCAPE"
    return "OTHER:" + lbl

def trace_column(x, y, z_ref):
    start = unreal.Vector(x, y, z_ref + 2000.0)
    end = unreal.Vector(x, y, z_ref - 1000.0)
    hits = unreal.SystemLibrary.line_trace_multi(
        world, start, end, unreal.TraceTypeQuery.ECC_VISIBILITY,
        True, ignore_actors, unreal.DrawDebugTrace.NONE, True
    )
    if not hits: return "NONE", z_ref
    cats = [(classify_actor(h.to_tuple()[9]), float(h.to_tuple()[5].z)) for h in hits]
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

angles = [i * (2.0 * math.pi / 16.0) for i in range(16)]
radii = [50.0, 100.0, 150.0, 250.0, 400.0, 600.0, 800.0, 1000.0]

summary = {"FAHRBAHN": 0, "BUERGERSTEIG": 0, "GEBAEUDE": 0, "LANDSCAPE": 0, "OTHER": 0, "NONE": 0}
by_actor = {}
wrong_dir_90 = 0
wrong_dir_45 = 0
z_bad = 0
records = []

for a in lamp_hisims:
    lbl = a.get_actor_label()
    by_actor[lbl] = {"total": 0, "FAHRBAHN": 0, "BUERGERSTEIG": 0, "GEBAEUDE": 0, "LANDSCAPE": 0, "wrong45": 0, "wrong90": 0}
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        for idx in range(c.get_instance_count()):
            wt = c.get_instance_transform(idx, world_space=True)
            x, y, z = wt.translation.x, wt.translation.y, wt.translation.z
            yaw = wt.rotation.rotator().yaw
            cat, gz = trace_column(x, y, z)
            key = cat if cat in summary else "OTHER"
            summary[key] += 1
            by_actor[lbl]["total"] += 1
            by_actor[lbl][key] = by_actor[lbl].get(key, 0) + 1
            dz = z - gz
            if abs(dz) > 25.0:
                z_bad += 1

            fb_pts = []
            for r in radii:
                for ang in angles:
                    px = x + r * math.cos(ang)
                    py = y + r * math.sin(ang)
                    pcat, _ = trace_column(px, py, z)
                    if pcat == "FAHRBAHN":
                        fb_pts.append((px - x, py - y, r))
                if len(fb_pts) >= 6 and r >= 400.0:
                    break

            err_deg = None
            target_yaw = None
            if fb_pts:
                wx = sum((dx / r) * (1.0 / (r * r)) for dx, dy, r in fb_pts)
                wy = sum((dy / r) * (1.0 / (r * r)) for dx, dy, r in fb_pts)
                if math.hypot(wx, wy) > 1e-9:
                    target_yaw = math.degrees(math.atan2(wy, wx))
                    diff = (target_yaw - yaw + 180.0) % 360.0 - 180.0
                    err_deg = abs(diff)
                    if err_deg > 45.0:
                        wrong_dir_45 += 1
                        by_actor[lbl]["wrong45"] += 1
                    if err_deg > 90.0:
                        wrong_dir_90 += 1
                        by_actor[lbl]["wrong90"] += 1

            records.append({
                "actor": lbl, "idx": idx,
                "x": round(x, 1), "y": round(y, 1), "z": round(z, 1), "gz": round(gz, 1), "dz": round(dz, 1),
                "yaw": round(yaw, 1), "target_yaw": round(target_yaw, 1) if target_yaw is not None else None,
                "err_deg": round(err_deg, 1) if err_deg is not None else None, "cat": cat
            })

# Compare against ge60_audit_before.json
with open(r"D:\SektorC\Scripts\ge60_audit_before.json", encoding="utf-8") as f:
    before = {(r["actor"], r["idx"]): r for r in json.load(f)}

moved_total = 0
rotated_total = 0
for r in records:
    b = before.get((r["actor"], r["idx"]))
    if b:
        if math.hypot(r["x"] - b["x"], r["y"] - b["y"]) > 1.0:
            moved_total += 1
        d_yaw = abs((r["yaw"] - b["yaw"] + 180.0) % 360.0 - 180.0)
        if d_yaw > 1.0:
            rotated_total += 1

dirty_pkgs = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()

print(f"\n=== POST-FIX AUDIT ({time.time() - t0:.2f}s) | Total={len(records)} ===")
print("SURFACE SUMMARY AFTER:", summary)
print(f"WRONG_DIR >45 deg: {wrong_dir_45} | >90 deg: {wrong_dir_90} | Z_BAD (>25cm): {z_bad}")
print(f"DIFF VS BEFORE: moved_xy={moved_total}, rotated_yaw={rotated_total}")
print(f"DIRTY PACKAGES: content={len(dirty_pkgs)}, maps={len(dirty_maps)}")
for k, v in by_actor.items():
    print(f"  {k}: {v}")

# Print any remaining >45 deg cases for inspection
rem = [r for r in records if r["err_deg"] is not None and r["err_deg"] > 45.0]
if rem:
    print(f"\nRemaining >45 deg ({len(rem)}):")
    for r in rem[:15]:
        print(" ", r)

with open(r"D:\SektorC\Scripts\ge60_audit_after.json", "w", encoding="utf-8") as f:
    json.dump(records, f, indent=2)

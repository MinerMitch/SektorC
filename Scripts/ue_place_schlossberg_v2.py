
import unreal, csv, math, random

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
actors = eas.get_all_level_actors()

ASSET_DIR = "/Game/SektorC/Requisiten/Schlossberg_v2"
CSV_PATH = r"D:\SektorC\Assets\04_Requisiten_v4\platzierung_ue5_koordinaten.csv"

ROAD_LABEL = "SM_Strassen_Fahrbahn_v6"
WATER_LABEL = "SM_Karte_v5_Wasser"

# Clean up any previous v2 HISM actors or stray empty actors from failed run
hism_template = None
for a in list(actors):
    lbl = a.get_actor_label()
    if lbl in ("HISM_SM_Mauer_Niedrig", "HISM_SM_Zaunsegment") or lbl.startswith("HISM_Schlossberg_v2_"):
        eas.destroy_actor(a)
    elif lbl == "HISM_SM_Poller":
        hism_template = a

if not hism_template:
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("HISM_SM_"):
            hism_template = a
            break

actors = eas.get_all_level_actors()
ignore_actors = [
    a for a in actors
    if any(a.get_actor_label().startswith(p) for p in ("HISM_", "SC_PCG", "Schild_", "BP_", "SC_Cam_", "SC_NPC_", "SC_Schneefall"))
]

def trace_surface(x, y, z_hint=3000.0):
    res = unreal.SystemLibrary.line_trace_single(
        world,
        unreal.Vector(x, y, z_hint + 3000.0),
        unreal.Vector(x, y, z_hint - 4000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        False, ignore_actors, unreal.DrawDebugTrace.NONE, True
    )
    if res:
        t = res.to_tuple()
        if t[0]:
            lbl = t[9].get_actor_label() if t[9] else ""
            return t[5].z, t[7], lbl
    return None, None, ""

def is_building(lbl):
    return lbl.startswith("SM_Gebaeude_") or lbl.startswith("SM_Landmark_")

# 1. Load all wall & fence ways from CSV
wall_ways = {}
fence_ways = {}
with open(CSV_PATH, encoding="utf-8-sig") as f:
    for row in csv.DictReader(f, delimiter=";"):
        ot = row["osm_typ"]
        if ot not in ("barrier=wall", "barrier=retaining_wall", "barrier=fence"):
            continue
        item = {
            "osm_typ": ot,
            "osm_id": row["osm_id"],
            "x": float(row["ue_x_cm"].replace(",", ".")),
            "y": float(row["ue_y_cm"].replace(",", ".")),
            "z": float(row["ue_z_cm"].replace(",", ".")),
            "yaw": float(row["ue_yaw_deg"].replace(",", ".")),
            "scale_x": float(row["skalierung_laenge"].replace(",", ".")) if row["skalierung_laenge"] else 1.0,
        }
        if ot in ("barrier=wall", "barrier=retaining_wall"):
            wall_ways.setdefault(item["osm_id"], []).append(item)
        else:
            fence_ways.setdefault(item["osm_id"], []).append(item)

def create_hism_actor(actor_label, mesh_name, transforms):
    sm = unreal.EditorAssetLibrary.load_asset(f"{ASSET_DIR}/{mesh_name}")
    if not sm:
        print("MISSING MESH:", mesh_name)
        return 0
    act = eas.duplicate_actor(hism_template, world)
    act.set_actor_label(actor_label)
    act.set_actor_location(unreal.Vector(0.0, 0.0, 0.0), False, False)
    comps = act.get_components_by_class(unreal.InstancedStaticMeshComponent)
    hism = comps[0]
    hism.clear_instances()
    hism.set_static_mesh(sm)
    hism.set_mobility(unreal.ComponentMobility.STATIC)
    hism.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
    hism.set_collision_profile_name("BlockAll")
    hism.set_cast_shadow(True)
    for tr in transforms:
        hism.add_instance(tr, world_space=True)
    return hism.get_instance_count()

# 2. Classify & Snap WALLS
tr_stuetz = []
tr_park_mauer = []
tr_vorgarten = []
skipped_walls = 0

for wid, segs in wall_ways.items():
    is_retaining = any(s["osm_typ"] == "barrier=retaining_wall" for s in segs)
    cx = sum(s["x"] for s in segs) / len(segs)
    cy = sum(s["y"] for s in segs) / len(segs)
    near_schlossberg = math.hypot(cx - (-27930.0), cy - (-118.0)) < 26000.0
    near_schlossteich = (-18000.0 <= cx <= 32000.0 and -16000.0 <= cy <= 36000.0)

    cross_slopes = []
    water_near = False
    for s in segs[::max(1, len(segs)//5)]:
        rad = math.radians(s["yaw"])
        nx, ny = -math.sin(rad), math.cos(rad)
        z_a, _, lbl_a = trace_surface(s["x"] + nx * 180.0, s["y"] + ny * 180.0, s["z"])
        z_b, _, lbl_b = trace_surface(s["x"] - nx * 180.0, s["y"] - ny * 180.0, s["z"])
        if lbl_a == WATER_LABEL or lbl_b == WATER_LABEL:
            water_near = True
        if z_a is not None and z_b is not None and not is_building(lbl_a) and not is_building(lbl_b):
            cross_slopes.append(abs(z_a - z_b) / 360.0)
    med_cross = sorted(cross_slopes)[len(cross_slopes)//2] if cross_slopes else 0.0

    if is_retaining or (med_cross > 0.28 and near_schlossberg):
        target_list = tr_stuetz
        is_large = True
    elif water_near or near_schlossteich or near_schlossberg:
        target_list = tr_park_mauer
        is_large = False
    else:
        target_list = tr_vorgarten
        is_large = False

    for s in segs:
        zc, _, lblc = trace_surface(s["x"], s["y"], s["z"])
        if zc is None or lblc == ROAD_LABEL or is_building(lblc) or lblc == WATER_LABEL:
            skipped_walls += 1
            continue
        rad = math.radians(s["yaw"])
        fx, fy = math.cos(rad), math.sin(rad)
        half_cm = max(50.0, s["scale_x"] * 100.0)
        z1, _, l1 = trace_surface(s["x"] - fx * half_cm, s["y"] - fy * half_cm, zc)
        z2, _, l2 = trace_surface(s["x"] + fx * half_cm, s["y"] + fy * half_cm, zc)
        valid_zs = [zc]
        if z1 is not None and not is_building(l1) and l1 != ROAD_LABEL:
            valid_zs.append(z1)
        if z2 is not None and not is_building(l2) and l2 != ROAD_LABEL:
            valid_zs.append(z2)
        if is_large:
            z_place = max(valid_zs) - 25.0
            if z_place - min(valid_zs) > 190.0:
                z_place = min(valid_zs) + 190.0
        else:
            z_place = (sum(valid_zs) / len(valid_zs)) - 8.0
            if z_place - min(valid_zs) > 100.0:
                z_place = min(valid_zs) + 100.0

        sx = max(0.35, min(1.8, s["scale_x"]))
        rot = unreal.Rotator()
        rot.yaw = s["yaw"]
        target_list.append(unreal.Transform(unreal.Vector(s["x"], s["y"], z_place), rot, unreal.Vector(sx, 1.0, 1.0)))

# 3. Classify & Snap FENCES / RAILINGS
tr_schmiede = []
tr_gelaender = []
tr_garten = []
skipped_fences = 0

for wid, segs in fence_ways.items():
    cx = sum(s["x"] for s in segs) / len(segs)
    cy = sum(s["y"] for s in segs) / len(segs)
    near_schlossberg = math.hypot(cx - (-27930.0), cy - (-118.0)) < 24000.0
    in_schlossteich_basin = (-16000.0 <= cx <= 30000.0 and -16000.0 <= cy <= 32000.0)

    near_water = False
    near_street = False
    avg_z = sum(s["z"] for s in segs) / len(segs)
    for s in segs[::max(1, len(segs)//4)]:
        rad = math.radians(s["yaw"])
        nx, ny = -math.sin(rad), math.cos(rad)
        for d in (300.0, 900.0):
            for sign in (-1.0, 1.0):
                _, _, lchk = trace_surface(s["x"] + nx * d * sign, s["y"] + ny * d * sign, s["z"])
                if lchk == WATER_LABEL:
                    near_water = True
                elif lchk in ("SM_Strassen_Buergersteige_v6", ROAD_LABEL):
                    near_street = True

    if near_water or (in_schlossteich_basin and avg_z < 1780.0):
        target_list = tr_gelaender
    elif near_street or near_schlossberg:
        target_list = tr_schmiede
    else:
        target_list = tr_garten

    for s in segs:
        zc, _, lblc = trace_surface(s["x"], s["y"], s["z"])
        if zc is None or lblc == ROAD_LABEL or is_building(lblc) or lblc == WATER_LABEL:
            skipped_fences += 1
            continue
        rad = math.radians(s["yaw"])
        fx, fy = math.cos(rad), math.sin(rad)
        half_cm = max(50.0, s["scale_x"] * 100.0)
        z1, _, l1 = trace_surface(s["x"] - fx * half_cm, s["y"] - fy * half_cm, zc)
        z2, _, l2 = trace_surface(s["x"] + fx * half_cm, s["y"] + fy * half_cm, zc)
        pitch = 0.0
        z_place = zc - 3.0
        if z1 is not None and z2 is not None and not is_building(l1) and not is_building(l2):
            dz = z2 - z1
            pitch = max(-26.0, min(26.0, math.degrees(math.atan2(dz, 2.0 * half_cm))))
            z_place = 0.5 * (z1 + z2) - 4.0
        sx = max(0.35, min(1.8, s["scale_x"]))
        rot = unreal.Rotator()
        rot.roll = 0.0
        rot.pitch = pitch
        rot.yaw = s["yaw"]
        target_list.append(unreal.Transform(unreal.Vector(s["x"], s["y"], z_place), rot, unreal.Vector(sx, 1.0, 1.0)))

# 4. New Chemnitz Props (Verteilerkasten, Infotafel, Poller)
rng = random.Random(2026)

tr_verteiler = []
placed_vk = []
for gx in range(-52000, 52001, 4500):
    for gy in range(-52000, 52001, 4500):
        if len(tr_verteiler) >= 38:
            break
        px = gx + rng.uniform(-1200, 1200)
        py = gy + rng.uniform(-1200, 1200)
        if any(math.hypot(px - ox, py - oy) < 9500.0 for ox, oy in placed_vk):
            continue
        z, _, lbl = trace_surface(px, py, 2500.0)
        if z is None or lbl != "SM_Strassen_Buergersteige_v6":
            continue
        clear = True
        road_dir = None
        for ang_deg in range(0, 360, 45):
            r = math.radians(ang_deg)
            dx, dy = math.cos(r), math.sin(r)
            _, _, l_near = trace_surface(px + dx * 110.0, py + dy * 110.0, z)
            if l_near == ROAD_LABEL or is_building(l_near) or l_near == WATER_LABEL:
                clear = False
                break
            _, _, l_far = trace_surface(px + dx * 320.0, py + dy * 320.0, z)
            if l_far == ROAD_LABEL and road_dir is None:
                road_dir = ang_deg
        if not clear or road_dir is None:
            continue
        rot = unreal.Rotator()
        rot.yaw = (road_dir - 90.0) % 360.0
        tr_verteiler.append(unreal.Transform(unreal.Vector(px, py, z - 2.0), rot, unreal.Vector(1, 1, 1)))
        placed_vk.append((px, py))

INFOTAFEL_CANDIDATES = [
    (-12800, -10200, 45.0),
    (-3500, 2600, 120.0),
    (4800, 6200, 160.0),
    (11500, 12000, 200.0),
    (-26500, -1200, 80.0),
    (-29200, 2400, 30.0),
    (-18500, -6800, 15.0),
    (-9000, 11500, 270.0),
    (2500, -8500, 90.0),
    (16500, -2500, 180.0),
    (-22000, 8500, 315.0),
    (4100, -39500, 0.0),
    (-34000, 1800, 90.0),
    (-15000, 4000, 60.0),
]
tr_infotafel = []
for cx, cy, yaw in INFOTAFEL_CANDIDATES:
    placed = False
    for rad_off in (0, 250, 500, 800, 1200):
        for a in range(0, 360, 45):
            px = cx + math.cos(math.radians(a)) * rad_off
            py = cy + math.sin(math.radians(a)) * rad_off
            z, _, lbl = trace_surface(px, py, 2500.0)
            if z is not None and lbl in ("SC_Landscape_Schlossberg", "SM_Strassen_Buergersteige_v6"):
                ok = True
                for ca in (0, 90, 180, 270):
                    _, _, lc = trace_surface(px + math.cos(math.radians(ca))*150.0, py + math.sin(math.radians(ca))*150.0, z)
                    if lc == ROAD_LABEL or lc == WATER_LABEL or is_building(lc):
                        ok = False
                        break
                if ok:
                    rot = unreal.Rotator()
                    rot.yaw = yaw
                    tr_infotafel.append(unreal.Transform(unreal.Vector(px, py, z - 3.0), rot, unreal.Vector(1, 1, 1)))
                    placed = True
                    break
        if placed:
            break

tr_poller = []
placed_pol = []
for gx in range(-45000, 45001, 5500):
    for gy in range(-45000, 45001, 5500):
        if len(tr_poller) >= 56:
            break
        px = gx + rng.uniform(-1000, 1000)
        py = gy + rng.uniform(-1000, 1000)
        if any(math.hypot(px - ox, py - oy) < 8500.0 for ox, oy in placed_pol):
            continue
        z, _, lbl = trace_surface(px, py, 2500.0)
        if z is None or lbl != "SM_Strassen_Buergersteige_v6":
            continue
        road_ang = None
        bad = False
        for a in range(0, 360, 45):
            r = math.radians(a)
            _, _, l1 = trace_surface(px + math.cos(r)*90.0, py + math.sin(r)*90.0, z)
            if l1 == ROAD_LABEL or is_building(l1) or l1 == WATER_LABEL:
                bad = True
                break
            _, _, l2 = trace_surface(px + math.cos(r)*260.0, py + math.sin(r)*260.0, z)
            if l2 == ROAD_LABEL and road_ang is None:
                road_ang = a
        if bad or road_ang is None:
            continue
        tang = math.radians(road_ang + 90.0)
        pair_ok = True
        pair_pts = []
        for off in (-75.0, 75.0):
            bx = px + math.cos(tang) * off
            by = py + math.sin(tang) * off
            bz, _, bl = trace_surface(bx, by, z)
            if bz is None or bl != "SM_Strassen_Buergersteige_v6":
                pair_ok = False
                break
            pair_pts.append((bx, by, bz))
        if pair_ok:
            for bx, by, bz in pair_pts:
                tr_poller.append(unreal.Transform(unreal.Vector(bx, by, bz - 2.0), unreal.Rotator(), unreal.Vector(1, 1, 1)))
            placed_pol.append((px, py))

# 5. Spawn all 9 HISM Actors
specs = [
    ("HISM_Schlossberg_v2_Stuetzmauer",     "SM_Stuetzmauer_Schlossberg",  tr_stuetz),
    ("HISM_Schlossberg_v2_Mauer_Park",      "SM_Mauer_Bruchstein_Park",    tr_park_mauer),
    ("HISM_Schlossberg_v2_Mauer_Vorgarten", "SM_Mauer_Vorgarten",          tr_vorgarten),
    ("HISM_Schlossberg_v2_Zaun_Schmiede",   "SM_Zaun_Schmiedeeisen",       tr_schmiede),
    ("HISM_Schlossberg_v2_Gelaender_Teich", "SM_Gelaender_Schlossteich",   tr_gelaender),
    ("HISM_Schlossberg_v2_Zaun_Garten",     "SM_Zaun_Garten",              tr_garten),
    ("HISM_Schlossberg_v2_Verteilerkasten", "SM_Verteilerkasten_Chemnitz", tr_verteiler),
    ("HISM_Schlossberg_v2_Infotafel",       "SM_Infotafel_Schlossteich",   tr_infotafel),
    ("HISM_Schlossberg_v2_Poller",          "SM_Poller_Chemnitz",          tr_poller),
]

print("=== PLACEMENT SUMMARY ===")
for lbl, mesh_name, trs in specs:
    cnt = create_hism_actor(lbl, mesh_name, trs)
    sample = f"sample=({trs[0].translation.x:.0f},{trs[0].translation.y:.0f},{trs[0].translation.z:.0f})" if trs else "empty"
    print(f"  {lbl}: {cnt} ({sample})")
print(f"  skipped_walls={skipped_walls}, skipped_fences={skipped_fences}")


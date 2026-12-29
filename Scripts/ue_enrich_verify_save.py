
import unreal, math, random, os, shutil

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
actors = eas.get_all_level_actors()

ROAD_LABEL = "SM_Strassen_Fahrbahn_v6"
WATER_LABEL = "SM_Karte_v5_Wasser"

ignore_actors = [
    a for a in actors
    if any(a.get_actor_label().startswith(p) for p in ("HISM_", "SC_PCG", "Schild_", "BP_", "SC_Cam_", "SC_NPC_", "SC_Schneefall"))
]

def trace_surface(x, y, z_hint=2500.0):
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

# 1. Enrich Verteilerkasten & Poller using known-good sidewalk positions from street lamps
lamp_pts = []
for a in actors:
    if a.get_actor_label().startswith("HISM_SM_Strassenlaterne"):
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                tr = c.get_instance_transform(i, world_space=True)
                lamp_pts.append((tr.translation.x, tr.translation.y, tr.translation.z, tr.rotation.rotator().yaw))

rng = random.Random(777)
rng.shuffle(lamp_pts)

def get_hism(label):
    for a in actors:
        if a.get_actor_label() == label:
            cs = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
            if cs:
                return cs[0]
    return None

vk_hism = get_hism("HISM_Schlossberg_v2_Verteilerkasten")
pol_hism = get_hism("HISM_Schlossberg_v2_Poller")

existing_vk = []
if vk_hism:
    for i in range(vk_hism.get_instance_count()):
        p = vk_hism.get_instance_transform(i, world_space=True).translation
        existing_vk.append((p.x, p.y))

    for lx, ly, lz, lyaw in lamp_pts:
        if vk_hism.get_instance_count() >= 34:
            break
        if any(math.hypot(lx - ox, ly - oy) < 8500.0 for ox, oy in existing_vk):
            continue
        # Offset 240cm parallel to street (90 deg from lamp arm)
        side_rad = math.radians(lyaw + 90.0)
        px = lx + math.cos(side_rad) * 240.0
        py = ly + math.sin(side_rad) * 240.0
        z, _, lbl = trace_surface(px, py, lz)
        if z is None or lbl not in ("SM_Strassen_Buergersteige_v6", "SC_Landscape_Schlossberg"):
            continue
        # Check 100cm clearance from road/buildings/water
        ok = True
        for ca in range(0, 360, 45):
            _, _, lc = trace_surface(px + math.cos(math.radians(ca))*100.0, py + math.sin(math.radians(ca))*100.0, z)
            if lc == ROAD_LABEL or lc == WATER_LABEL or is_building(lc):
                ok = False
                break
        if not ok:
            continue
        rot = unreal.Rotator()
        rot.yaw = (lyaw - 90.0) % 360.0
        vk_hism.add_instance(unreal.Transform(unreal.Vector(px, py, z - 2.0), rot, unreal.Vector(1, 1, 1)), world_space=True)
        existing_vk.append((px, py))

existing_pol = []
if pol_hism:
    for i in range(pol_hism.get_instance_count()):
        p = pol_hism.get_instance_transform(i, world_space=True).translation
        existing_pol.append((p.x, p.y))

    for lx, ly, lz, lyaw in lamp_pts:
        if pol_hism.get_instance_count() >= 48:
            break
        if any(math.hypot(lx - ox, ly - oy) < 7500.0 for ox, oy in existing_pol):
            continue
        side_rad = math.radians(lyaw + 90.0)
        pair = []
        ok = True
        for off in (220.0, 370.0):
            px = lx + math.cos(side_rad) * off
            py = ly + math.sin(side_rad) * off
            z, _, lbl = trace_surface(px, py, lz)
            if z is None or lbl != "SM_Strassen_Buergersteige_v6":
                ok = False
                break
            for ca in (0, 90, 180, 270):
                _, _, lc = trace_surface(px + math.cos(math.radians(ca))*70.0, py + math.sin(math.radians(ca))*70.0, z)
                if lc == ROAD_LABEL or lc == WATER_LABEL or is_building(lc):
                    ok = False
                    break
            if not ok:
                break
            pair.append((px, py, z))
        if ok and len(pair) == 2:
            for px, py, z in pair:
                pol_hism.add_instance(unreal.Transform(unreal.Vector(px, py, z - 2.0), unreal.Rotator(), unreal.Vector(1, 1, 1)), world_space=True)
            existing_pol.append((lx, ly))

# 2. Verify ALL 9 new HISM actors (counts, collision, zero floating!)
print("=== FINAL VERIFICATION OF ALL NEW HISM ACTORS ===")
v2_labels = [
    "HISM_Schlossberg_v2_Stuetzmauer",
    "HISM_Schlossberg_v2_Mauer_Park",
    "HISM_Schlossberg_v2_Mauer_Vorgarten",
    "HISM_Schlossberg_v2_Zaun_Schmiede",
    "HISM_Schlossberg_v2_Gelaender_Teich",
    "HISM_Schlossberg_v2_Zaun_Garten",
    "HISM_Schlossberg_v2_Verteilerkasten",
    "HISM_Schlossberg_v2_Infotafel",
    "HISM_Schlossberg_v2_Poller",
]
sample_locs = {}
for lbl in v2_labels:
    h = get_hism(lbl)
    if not h:
        print(f"  {lbl}: MISSING")
        continue
    cnt = h.get_instance_count()
    coll = h.get_collision_enabled()
    bb = h.static_mesh.get_bounding_box()
    # Audit ground anchor on up to 60 samples: check if bottom of foundation (z + bb.min.z) is <= ground!
    step = max(1, cnt // 60)
    float_cnt = 0
    best_pt = None
    for idx in range(0, cnt, step):
        tr = h.get_instance_transform(idx, world_space=True)
        loc = tr.translation
        if best_pt is None:
            best_pt = (loc.x, loc.y, loc.z, tr.rotation.rotator().yaw)
        gz, _, _ = trace_surface(loc.x, loc.y, loc.z)
        if gz is not None and (loc.z + bb.min.z) > gz + 5.0:
            float_cnt += 1
    sample_locs[lbl] = best_pt
    print(f"  {lbl}: count={cnt} coll={coll} foundation_minZ={bb.min.z:.0f}cm floating={float_cnt}")

# 3. Save all dirty packages & current level
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_pkgs = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"DIRTY PACKAGES AFTER SAVE: content={len(dirty_pkgs)}, maps={len(dirty_maps)}")

# 4. Pick great camera viewpoints for 3 daylight screenshots & save them to user's Downloads for CopyToBox
# Find a Stuetzmauer cluster, a Gelaender_Teich/Schlossteich meadow cluster, and a Vorgarten/Salzstrasse cluster
def find_best_view(hism_label, target_xy=None):
    h = get_hism(hism_label)
    if not h or h.get_instance_count() == 0:
        return (-16930, -8118, 2200, 0)
    best = None
    best_d = 1e18
    for i in range(h.get_instance_count()):
        tr = h.get_instance_transform(i, world_space=True)
        p = tr.translation
        d = math.hypot(p.x - target_xy[0], p.y - target_xy[1]) if target_xy else 0
        if d < best_d:
            best_d = d
            best = (p.x, p.y, p.z, tr.rotation.rotator().yaw)
    return best

v1 = find_best_view("HISM_Schlossberg_v2_Stuetzmauer", (-20000, -5000))
v2 = find_best_view("HISM_Schlossberg_v2_Gelaender_Teich", (-3000, 2000))
v3 = find_best_view("HISM_Schlossberg_v2_Mauer_Vorgarten", (-16930, -8118))

print("SHOT TARGETS:")
print("  1 (Stuetzmauer):", v1)
print("  2 (Schlossteich Wiesen+Gelaender):", v2)
print("  3 (Salzstrasse/Vorgarten):", v3)


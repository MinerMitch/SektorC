
import unreal, os, json, math

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sm_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

all_actors = act_sub.get_all_level_actors()
landscape = None
hism_actors = []
ignore_non_ground = []

for a in all_actors:
    lbl = a.get_actor_label()
    cls = a.get_class().get_name()
    folder = str(a.get_folder_path())
    if lbl == "SC_Landscape_Schlossberg":
        landscape = a
    elif not (lbl.startswith("SM_Gelaende_") or lbl.startswith("SM_Strassen_")):
        o, e = a.get_actor_bounds(False)
        if (o.x - e.x < -66000 or o.x + e.x > 66000 or o.y - e.y < -66000 or o.y + e.y > 66000):
            ignore_non_ground.append(a)
    if "Erweiterung_NWO" in folder:
        for hc in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
            hism_actors.append((lbl, hc))

# 1. Finish 40m border strip HISM snap cleanly
CORE_CM = 68040.0
BAND_CM = 4000.0
snapped = 0

def get_ground_z(x, y):
    hit = unreal.SystemLibrary.line_trace_single(
        world,
        unreal.Vector(x, y, 50000.0),
        unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.ECC_VISIBILITY,
        True,
        ignore_non_ground,
        unreal.DrawDebugTrace.NONE,
        True
    )
    if hit:
        d = hit.to_tuple()
        if d[0] and d[9]:
            return d[5].z, d[9].get_actor_label()
    return None, None

for lbl, hc in hism_actors:
    cnt = hc.get_instance_count()
    for i in range(cnt):
        xf = hc.get_instance_transform(i, world_space=True)
        loc = xf.translation
        x, y = loc.x, loc.y
        near_w = (-CORE_CM - BAND_CM <= x <= -CORE_CM + 500) and (-CORE_CM - BAND_CM <= y <= CORE_CM + 500)
        near_e = (CORE_CM - 500 <= x <= CORE_CM + BAND_CM) and (-CORE_CM - BAND_CM <= y <= CORE_CM + 500)
        near_n = (-CORE_CM - BAND_CM <= x <= CORE_CM + BAND_CM) and (-CORE_CM - BAND_CM <= y <= -CORE_CM + 500)
        if near_w or near_e or near_n:
            sz, _ = get_ground_z(x, y)
            if sz is not None and 2.0 < abs(sz - loc.z) < 250.0:
                xf.translation = unreal.Vector(x, y, sz)
                hc.update_instance_transform(i, xf, world_space=True, mark_render_state_dirty=True, teleport=True)
                snapped += 1

print(f"Re-snapped {snapped} NWO HISM instances in 40m border strip.")

# 2. Measure exact POST-FIX border height differences (25cm inside vs 25cm outside, avoiding buildings)
# Also measure excluding river bed (Wasser) and overall
def measure_seam(side, step=1000.0):
    diffs = []
    n = int(round((2 * CORE_CM - 400.0) / step))
    for i in range(n):
        c = -CORE_CM + 200.0 + i * step
        if side == "west":
            z_in, _ = get_ground_z(-CORE_CM + 25.0, c)
            z_out, l_out = get_ground_z(-CORE_CM - 25.0, c)
        elif side == "east":
            z_in, _ = get_ground_z(CORE_CM - 25.0, c)
            z_out, l_out = get_ground_z(CORE_CM + 25.0, c)
        else:
            z_in, _ = get_ground_z(c, -CORE_CM + 25.0)
            z_out, l_out = get_ground_z(c, -CORE_CM - 25.0)
        if z_in is not None and z_out is not None:
            diffs.append(abs(z_out - z_in))
    diffs.sort()
    return {
        "count": len(diffs),
        "mean_cm": round(sum(diffs)/len(diffs), 2) if diffs else -1,
        "median_cm": round(diffs[len(diffs)//2], 2) if diffs else -1,
        "p95_cm": round(diffs[int(0.95*len(diffs))], 2) if diffs else -1,
        "max_cm": round(diffs[-1], 2) if diffs else -1,
    }

seam_stats = {
    "west": measure_seam("west"),
    "east": measure_seam("east"),
    "north": measure_seam("north"),
}
print("POST-FIX SEAM STATS (25cm in vs 25cm out):", json.dumps(seam_stats))

# 3. Find best clean road crossing on West, East, North & run multi-segment ground-following Sphere Sweeps!
# Test from 50m inside core to 150m into new sector in 5m steps (following terrain Z + dz)
def test_road_sweep(side, coord, dz, radius):
    hits_found = []
    # 40 segments of 500cm (5m) from -50m (inside) to +150m (outside)
    for step_i in range(40):
        d0 = -5000.0 + step_i * 500.0
        d1 = d0 + 500.0
        if side == "west":
            x0, y0 = -CORE_CM - d0, coord
            x1, y1 = -CORE_CM - d1, coord
        elif side == "east":
            x0, y0 = CORE_CM + d0, coord
            x1, y1 = CORE_CM + d1, coord
        else: # north
            x0, y0 = coord, -CORE_CM - d0
            x1, y1 = coord, -CORE_CM - d1
        gz0, _ = get_ground_z(x0, y0)
        gz1, _ = get_ground_z(x1, y1)
        if gz0 is None or gz1 is None:
            continue
        hit = unreal.SystemLibrary.sphere_trace_single(
            world,
            unreal.Vector(x0, y0, gz0 + dz),
            unreal.Vector(x1, y1, gz1 + dz),
            radius,
            unreal.TraceTypeQuery.ECC_VISIBILITY,
            False, # simple collision query (what character/vehicle uses!)
            [],
            unreal.DrawDebugTrace.NONE,
            True
        )
        if hit:
            d = hit.to_tuple()
            if d[0] and d[9]:
                hits_found.append((round(d0/100,1), d[9].get_actor_label(), [round(d[5].x,1), round(d[5].y,1), round(d[5].z,1)]))
    return hits_found

# Pick road crossings where expansion road exists AND sweep is clear of random buildings (true road corridor!)
def find_best_road_crossing(side):
    best = None
    for i in range(-60, 61):
        coord = i * 1000.0
        if side == "west":
            gz, lbl = get_ground_z(-CORE_CM - 300.0, coord)
        elif side == "east":
            gz, lbl = get_ground_z(CORE_CM + 300.0, coord)
        else:
            gz, lbl = get_ground_z(coord, -CORE_CM - 300.0)
        if lbl and lbl.startswith("SM_Strassen_"):
            h_p = test_road_sweep(side, coord, 90.0, 34.0)
            h_c = test_road_sweep(side, coord, 60.0, 45.0)
            score = len(h_p) + len(h_c)
            if best is None or score < best["score"]:
                best = {"side": side, "coord": coord, "gz": gz, "player_hits": h_p, "car_hits": h_c, "score": score}
            if score == 0:
                break
    return best

best_crossings = {}
for side in ("north", "west", "east"):
    b = find_best_road_crossing(side)
    best_crossings[side] = b
    print(f"SWEEP {side.upper():5s} at coord={b['coord']:.0f}: player_90cm_hits={len(b['player_hits'])}, car_60cm_hits={len(b['car_hits'])}")
    if b["player_hits"]:
        print("   player hits:", b["player_hits"][:3])
    if b["car_hits"]:
        print("   car hits:", b["car_hits"][:3])

# 4. Verify all 17 NWO meshes have simple=0 and CTF_USE_COMPLEX_AS_SIMPLE
nwo_meshes = sorted(unreal.EditorAssetLibrary.list_assets("/Game/SektorC/Map/Erweiterung_NWO/Meshes", recursive=True))
bad_meshes = []
for ap in nwo_meshes:
    sm = unreal.EditorAssetLibrary.load_asset(ap)
    if isinstance(sm, unreal.StaticMesh):
        sc = sm_sub.get_simple_collision_count(sm)
        bs = sm.get_editor_property("body_setup")
        ctf = bs.get_editor_property("collision_trace_flag") if bs else None
        if sc != 0 or ctf != unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
            bad_meshes.append((ap, sc, str(ctf)))
print(f"NWO MESH COLLISION CHECK: {len(nwo_meshes)} checked, {len(bad_meshes)} bad")

# 5. Take 3 SceneCapture2D screenshots right at the 3 road transitions
shot_dir = r"D:\SektorC\Screenshots\ge79"
os.makedirs(shot_dir, exist_ok=True)

def capture_shot(filename, cam_loc, look_at):
    rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cap = act_sub.spawn_actor_from_class(unreal.SceneCapture2D, cam_loc)
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, look_at)
    cap.set_actor_rotation(rot, False)
    comp = cap.capture_component2d
    comp.texture_target = rt
    comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
    comp.fov_angle = 75.0
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, shot_dir, filename)
    act_sub.destroy_actor(cap)
    # Rename if UE didn't add .png
    p_no_ext = os.path.join(shot_dir, filename)
    p_png = p_no_ext if filename.endswith(".png") else p_no_ext + ".png"
    if os.path.exists(p_no_ext) and not filename.endswith(".png"):
        os.replace(p_no_ext, p_png)
    print(f"Captured {p_png} ({os.path.getsize(p_png)//1024 if os.path.exists(p_png) else 0} KB)")

# North transition: standing 25m inside core, looking North across Y = -68040 into SM_Gelaende_Nord / SM_Strassen_Nord
bn = best_crossings["north"]
gn_z, _ = get_ground_z(bn["coord"], -CORE_CM + 2500.0)
capture_shot("01_uebergang_nord.png",
             unreal.Vector(bn["coord"] + 600.0, -CORE_CM + 2500.0, (gn_z or bn["gz"]) + 450.0),
             unreal.Vector(bn["coord"], -CORE_CM - 3500.0, (bn["gz"] or 0) + 120.0))

# West transition: standing 25m inside core, looking West across X = -68040
bw = best_crossings["west"]
gw_z, _ = get_ground_z(-CORE_CM + 2500.0, bw["coord"])
capture_shot("02_uebergang_west.png",
             unreal.Vector(-CORE_CM + 2500.0, bw["coord"] + 600.0, (gw_z or bw["gz"]) + 450.0),
             unreal.Vector(-CORE_CM - 3500.0, bw["coord"], (bw["gz"] or 0) + 120.0))

# East transition: standing 25m inside core, looking East across X = +68040
be = best_crossings["east"]
ge_z, _ = get_ground_z(CORE_CM - 2500.0, be["coord"])
capture_shot("03_uebergang_ost.png",
             unreal.Vector(CORE_CM - 2500.0, be["coord"] + 600.0, (ge_z or be["gz"]) + 450.0),
             unreal.Vector(CORE_CM + 3500.0, be["coord"], (be["gz"] or 0) + 120.0))

# 6. Save all dirty packages & verify 0 dirty content / 0 dirty maps!
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_content = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"DIRTY CHECK: content={len(dirty_content)}, maps={len(dirty_maps)}")

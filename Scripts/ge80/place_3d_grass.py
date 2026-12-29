
import unreal, math, random, time

t0 = time.time()
world = unreal.EditorLevelLibrary.get_editor_world()
eal = unreal.EditorAssetLibrary
subsys = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
actor_subsys = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

sm_kurz = eal.load_asset("/Game/SektorC/Foliage/Gras_Sommer/SM_Gras_Bueschel_Kurz")
sm_hoch = eal.load_asset("/Game/SektorC/Foliage/Gras_Sommer/SM_Gras_Bueschel_Hoch")
sm_wild = eal.load_asset("/Game/SektorC/Foliage/Gras_Sommer/SM_Gras_Wildblumen")
if not (sm_kurz and sm_hoch and sm_wild):
    raise RuntimeError("Missing imported 3D grass meshes!")

# Remove any previous GE-80 grass actors so script is 100% idempotent
removed = 0
for a in list(unreal.EditorLevelLibrary.get_all_level_actors()):
    if a.get_actor_label().startswith("HISM_Gras_") or ("Season_3D_Grass" in [str(t) for t in a.tags]):
        actor_subsys.destroy_actor(a)
        removed += 1
if removed:
    print(f"Removed {removed} previous grass actors.")

# Find Landscape, 5 NWO Gelaende actors, and Wasser actor
landscape_actor = None
nwo_gelaende = {}
wasser_actor = None
wasser_had_no_coll = False
wasser_comp = None

for a in unreal.EditorLevelLibrary.get_all_level_actors():
    lbl = a.get_actor_label()
    if lbl == "SC_Landscape_Schlossberg":
        landscape_actor = a
    elif lbl.startswith("SM_Gelaende_"):
        nwo_gelaende[lbl] = a
    elif lbl == "SM_Karte_v5_Wasser":
        wasser_actor = a

# Check if SM_Karte_v5_Wasser blocks Visibility trace; if not, temporarily enable query collision during trace
orig_wasser_resp = None
if wasser_actor:
    comps = wasser_actor.get_components_by_class(unreal.StaticMeshComponent)
    if comps:
        wasser_comp = comps[0]
        orig_wasser_coll = wasser_comp.get_collision_enabled()
        orig_wasser_resp = wasser_comp.get_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY)
        if orig_wasser_coll == unreal.CollisionEnabled.NO_COLLISION or orig_wasser_resp != unreal.CollisionResponseType.ECR_BLOCK:
            wasser_comp.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
            wasser_comp.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY, unreal.CollisionResponseType.ECR_BLOCK)
            wasser_had_no_coll = True
            print("Temporarily enabled Visibility trace blocking on SM_Karte_v5_Wasser to exclude water.")

def is_valid_meadow_hit(hit, allowed_label):
    if not hit:
        return False, None, None
    # Unpack HitResult
    tup = hit.to_tuple()
    # In UE5 Python HitResult.to_tuple() -> use attributes via break_hit_result
    res = hit.to_tuple()
    # break_hit_result returns:
    # (blocking_hit, initial_overlap, time, distance, location, impact_point, normal, impact_normal,
    #  phys_mat, hit_actor, hit_component, hit_bone_name, bone_name, hit_item, element_index, face_index, trace_start, trace_end)
    blocking = res[0]
    if not blocking:
        return False, None, None
    impact_pt = res[5]
    impact_n = res[7]
    hit_actor = res[9]
    hit_comp = res[10]
    face_idx = res[15]
    if not hit_actor:
        return False, None, None
    if hit_actor.get_actor_label() != allowed_label:
        return False, None, None
    # Slope filter: < 38 degrees (cos(38 deg) = 0.788)
    if impact_n.z < 0.788:
        return False, None, None
    # On NWO Gelaende meshes, exclude Water material slot (slot 1 = Wasser)
    if allowed_label.startswith("SM_Gelaende_") and hit_comp and face_idx >= 0:
        try:
            mat = hit_comp.get_material_from_collision_face_index(face_idx)
            if mat and "wasser" in mat.get_name().lower():
                return False, None, None
        except Exception:
            pass
    return True, impact_pt, impact_n

def make_transform(pt, normal, rng, scale_min, scale_max):
    yaw = rng.uniform(0.0, 360.0)
    # Gently tilt up to ~55% of terrain slope
    nx = normal.x * 0.55
    ny = normal.y * 0.55
    pitch = math.degrees(math.asin(max(-0.5, min(0.5, -nx))))
    roll  = math.degrees(math.asin(max(-0.5, min(0.5, ny))))
    sc_xy = rng.uniform(scale_min, scale_max)
    sc_z  = sc_xy * rng.uniform(0.88, 1.18)
    loc = unreal.Vector(pt.x, pt.y, pt.z - 2.0)
    rot = unreal.Rotator(roll, pitch, yaw)
    return unreal.Transform(loc, rot, unreal.Vector(sc_xy, sc_xy, sc_z))

def spawn_grass_actor(actor_label, kurz_xforms, hoch_xforms, wild_xforms):
    act = actor_subsys.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
    act.set_actor_label(actor_label)
    act.set_folder_path("09_Jahreszeiten_Gras")
    act.tags = ["Season_3D_Grass"]

    root_handles = subsys.k2_gather_subobject_data_for_instance(act)
    root_handle = root_handles[0]

    # Add SceneComponent root if needed
    root_params = unreal.AddNewSubobjectParams()
    root_params.parent_handle = root_handle
    root_params.new_class = unreal.SceneComponent
    root_h, _ = subsys.add_new_subobject(root_params)

    specs = [
        ("HISM_Kurz", sm_kurz, kurz_xforms),
        ("HISM_Hoch", sm_hoch, hoch_xforms),
        ("HISM_Wildblumen", sm_wild, wild_xforms),
    ]
    total_added = 0
    for cname, sm, xforms in specs:
        if not xforms:
            continue
        p = unreal.AddNewSubobjectParams()
        p.parent_handle = root_h
        p.new_class = unreal.HierarchicalInstancedStaticMeshComponent
        ch, _ = subsys.add_new_subobject(p)
        subsys.rename_subobject(ch, unreal.Text(cname))
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(ch))
        comp.set_static_mesh(sm)
        comp.set_editor_property("cast_shadow", False)
        comp.set_editor_property("affect_distance_field_lighting", False)
        comp.set_editor_property("instance_start_cull_distance", 5500)
        comp.set_editor_property("instance_end_cull_distance", 9500)
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        comp.add_instances(xforms, False)
        total_added += len(xforms)
    return total_added

def trace_region(allowed_label, x_min, x_max, y_min, y_max, step, seed, exclude_box=None, max_hits=999999):
    rng = random.Random(seed)
    kurz, hoch, wild = [], [], []
    jitter = step * 0.42
    nx = int((x_max - x_min) / step)
    ny = int((y_max - y_min) / step)
    ignore = []
    q = unreal.TraceTypeQuery.ECC_VISIBILITY
    dbg = unreal.DrawDebugTrace.NONE
    hits = 0
    for ix in range(nx):
        bx = x_min + (ix + 0.5) * step
        for iy in range(ny):
            by = y_min + (iy + 0.5) * step
            if exclude_box:
                ex0, ex1, ey0, ey1 = exclude_box
                if ex0 <= bx <= ex1 and ey0 <= by <= ey1:
                    continue
            px = bx + rng.uniform(-jitter, jitter)
            py = by + rng.uniform(-jitter, jitter)
            hit = unreal.SystemLibrary.line_trace_single(
                world,
                unreal.Vector(px, py, 50000.0),
                unreal.Vector(px, py, -50000.0),
                q, True, ignore, dbg, True
            )
            ok, pt, n = is_valid_meadow_hit(hit, allowed_label)
            if not ok:
                continue
            r = rng.random()
            if r < 0.58:
                kurz.append(make_transform(pt, n, rng, 1.05, 1.55))
            elif r < 0.84:
                hoch.append(make_transform(pt, n, rng, 0.90, 1.40))
            else:
                wild.append(make_transform(pt, n, rng, 0.95, 1.38))
            hits += 1
            if hits >= max_hits:
                return kurz, hoch, wild
    return kurz, hoch, wild

total_grass = 0

# 1. Schlosberg Kern (dense inner core + medium outer belt)
if landscape_actor:
    # Inner core: -34000..+34000 at 240 cm step (dense lush meadows at Schlossberg/Schlossteich/Salzstrasse)
    k1, h1, w1 = trace_region("SC_Landscape_Schlossberg", -34000, 34000, -34000, 34000, 270.0, 8001, max_hits=999999)
    # Outer belt: -66000..+66000 excluding inner core, at 460 cm step
    k2, h2, w2 = trace_region("SC_Landscape_Schlossberg", -66000, 66000, -66000, 66000, 620.0, 8002, exclude_box=(-34000, 34000, -34000, 34000), max_hits=999999)
    n_kern = spawn_grass_actor("HISM_Gras_Kern", k1 + k2, h1 + h2, w1 + w2)
    total_grass += n_kern
    print(f"HISM_Gras_Kern: {n_kern} instances (kurz={len(k1)+len(k2)}, hoch={len(h1)+len(h2)}, wild={len(w1)+len(w2)})")

# 2. 5 NWO Sectors
for idx, (lbl, act) in enumerate(sorted(nwo_gelaende.items())):
    bo, be = act.get_actor_bounds(False)
    x0, x1 = bo.x - be.x + 200.0, bo.x + be.x - 200.0
    y0, y1 = bo.y - be.y + 200.0, bo.y + be.y - 200.0
    # Choose step so each sector gets ~5000-7000 lush meadow clumps
    area = max(1.0, (x1 - x0) * (y1 - y0))
    step = max(900.0, min(1600.0, math.sqrt(area / 10000.0)))
    k, h, w = trace_region(lbl, x0, x1, y0, y1, step, 8100 + idx, max_hits=999999)
    short = lbl.replace("SM_Gelaende_", "")
    n_sec = spawn_grass_actor(f"HISM_Gras_NWO_{short}", k, h, w)
    total_grass += n_sec
    print(f"HISM_Gras_NWO_{short}: {n_sec} instances (step={step:.0f} cm)")

# Restore SM_Karte_v5_Wasser collision if we touched it
if wasser_comp:
    wasser_comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    print("Restored SM_Karte_v5_Wasser to NO_COLLISION.")
if False:
    wasser_comp.set_collision_enabled(orig_wasser_coll)
    wasser_comp.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY, orig_wasser_resp)
    print("Restored SM_Karte_v5_Wasser original collision.")

print(f"TOTAL_3D_GRASS_INSTANCES: {total_grass} in {time.time() - t0:.1f}s")

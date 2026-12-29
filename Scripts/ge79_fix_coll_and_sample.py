
import unreal, json, os

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
sm_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

# A) Fix collision on all 17 NWO meshes
mesh_assets = sorted(unreal.EditorAssetLibrary.list_assets("/Game/SektorC/Map/Erweiterung_NWO/Meshes", recursive=True))
fixed_meshes = []
for ap in mesh_assets:
    obj = unreal.EditorAssetLibrary.load_asset(ap)
    if isinstance(obj, unreal.StaticMesh):
        before_cnt = sm_sub.get_simple_collision_count(obj)
        bs = obj.get_editor_property("body_setup")
        before_ctf = str(bs.get_editor_property("collision_trace_flag")) if bs else "None"

        obj.modify()
        sm_sub.remove_collisions(obj)
        bs = obj.get_editor_property("body_setup")
        if bs:
            bs.modify()
            bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            obj.set_editor_property("body_setup", bs)
        unreal.EditorAssetLibrary.save_loaded_asset(obj, only_if_is_dirty=False)

        after_cnt = sm_sub.get_simple_collision_count(obj)
        after_ctf = str(bs.get_editor_property("collision_trace_flag")) if bs else "None"
        fixed_meshes.append((ap.split("/")[-1], before_cnt, before_ctf, after_cnt, after_ctf))

# Force physics state refresh on all NWO actors so live traces immediately see CTF_USE_COMPLEX_AS_SIMPLE!
all_actors = act_sub.get_all_level_actors()
refreshed = 0
lb = None
nwo_bounds = {}
for a in all_actors:
    lbl = a.get_actor_label()
    if lbl == "SC_Landscape_Schlossberg":
        o, e = a.get_actor_bounds(False)
        lb = {"min": [o.x - e.x, o.y - e.y, o.z - e.z], "max": [o.x + e.x, o.y + e.y, o.z + e.z]}
    if lbl.startswith("SM_Gelaende_") or lbl.startswith("SM_Strassen_") or lbl.startswith("SM_Gebaeude_") or lbl.startswith("SM_Landmark_"):
        if "Erweiterung_NWO" in str(a.get_folder_path()):
            smc = a.static_mesh_component
            if smc:
                # Toggle collision or re-assign mesh to force BodyInstance recreate
                sm = smc.static_mesh
                smc.set_static_mesh(None)
                smc.set_static_mesh(sm)
                refreshed += 1
            o, e = a.get_actor_bounds(False)
            if lbl.startswith("SM_Gelaende_") or lbl.startswith("SM_Strassen_"):
                nwo_bounds[lbl] = {"min": [round(o.x-e.x,1), round(o.y-e.y,1), round(o.z-e.z,1)], "max": [round(o.x+e.x,1), round(o.y+e.y,1), round(o.z+e.z,1)]}

print(f"FIXED MESHES: {len(fixed_meshes)}, REFRESHED ACTORS: {refreshed}")
for name, bc, bctf, ac, actf in fixed_meshes:
    if bctf != actf or bc != ac:
        print(f"  CHANGED {name}: simple {bc}->{ac}, ctf {bctf.split('.')[-1]}->{actf.split('.')[-1]}")

print("NWO UE BOUNDS:")
for k, v in sorted(nwo_bounds.items()):
    print(f"  {k:32s} min={v['min']} max={v['max']}")

# Verify immediately: test the exact same 3 coordinates that hit invisible walls earlier!
xmin, ymin = lb["min"][0], lb["min"][1]
xmax, ymax = lb["max"][0], lb["max"][1]

for sname, p0, p1 in [
    ("West_Y0",  unreal.Vector(xmin + 5000, 0, 2270), unreal.Vector(xmin - 15000, 0, 2270)),
    ("Ost_Y0",   unreal.Vector(xmax - 5000, 0, 620),  unreal.Vector(xmax + 15000, 0, 620)),
    ("Nord_X0",  unreal.Vector(0, ymin + 5000, 4050), unreal.Vector(0, ymin - 15000, 4050)),
]:
    hit = unreal.SystemLibrary.sphere_trace_single(world, p0, p1, 34.0, unreal.TraceTypeQuery.ECC_VISIBILITY, False, [], unreal.DrawDebugTrace.NONE, True)
    if hit:
        d = hit.to_tuple()
        if d[0]:
            act = d[9]
            imp = d[5]
            print(f"  POST-FIX TEST {sname}: HIT {act.get_actor_label()} at ({imp.x:.1f}, {imp.y:.1f}, {imp.z:.1f}) dist={d[3]:.1f}")
        else:
            print(f"  POST-FIX TEST {sname}: CLEAR!")
    else:
        print(f"  POST-FIX TEST {sname}: CLEAR!")

# B) High-res border height sampling (every 200 cm = 2 m)
def trace_multi(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(
        world,
        unreal.Vector(x, y, 50000.0),
        unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.ECC_VISIBILITY,
        True,
        [],
        unreal.DrawDebugTrace.NONE,
        True
    )
    res = []
    if hits:
        for h in hits:
            d = h.to_tuple()
            act = d[9]
            imp = d[5]
            if act:
                res.append((imp.z, act.get_actor_label(), act.get_class().get_name()))
    return res

def sample_landscape_z(x, y):
    hits = trace_multi(x, y)
    lz = None
    rz_core = None
    for z, lbl, cls in hits:
        if cls == "Landscape" or lbl == "SC_Landscape_Schlossberg":
            if lz is None:
                lz = z
        elif ("Strassen" in lbl or "Fahrbahn" in lbl) and "Erweiterung_NWO" not in lbl and not lbl.startswith("SM_Strassen_"):
            if rz_core is None:
                rz_core = z
    return lz, rz_core

step = 200.0
ny = int(round((ymax - ymin) / step)) + 1
nx = int(round((xmax - xmin) / step)) + 1

west_profile = []
for i in range(ny):
    y = min(ymax - 10.0, max(ymin + 10.0, ymin + i * step))
    lz, rz = sample_landscape_z(xmin + 20.0, y)
    west_profile.append([round(y, 2), round(lz, 3) if lz is not None else None, round(rz, 3) if rz is not None else None])

east_profile = []
for i in range(ny):
    y = min(ymax - 10.0, max(ymin + 10.0, ymin + i * step))
    lz, rz = sample_landscape_z(xmax - 20.0, y)
    east_profile.append([round(y, 2), round(lz, 3) if lz is not None else None, round(rz, 3) if rz is not None else None])

north_profile = []
for i in range(nx):
    x = min(xmax - 10.0, max(xmin + 10.0, xmin + i * step))
    lz, rz = sample_landscape_z(x, ymin + 20.0)
    north_profile.append([round(x, 2), round(lz, 3) if lz is not None else None, round(rz, 3) if rz is not None else None])

# Find road crossings where BOTH core road AND expansion road exist near the border
def find_road_crossings(side):
    crossings = []
    if side == "west":
        for i in range(0, ny, 5):
            y = ymin + i * step
            ehits = trace_multi(xmin - 300.0, y)
            if any("SM_Strassen_" in lbl for _, lbl, _ in ehits):
                chits = trace_multi(xmin + 300.0, y)
                lz = next((z for z, lbl, cls in chits if cls == "Landscape"), None)
                has_core_road = any(("Strassen" in lbl or "Fahrbahn" in lbl) and not lbl.startswith("SM_Strassen_") for _, lbl, _ in chits)
                if lz is not None:
                    crossings.append({"x": xmin, "y": round(y,1), "z": round(lz,1), "core_road": has_core_road})
    elif side == "east":
        for i in range(0, ny, 5):
            y = ymin + i * step
            ehits = trace_multi(xmax + 300.0, y)
            if any("SM_Strassen_" in lbl for _, lbl, _ in ehits):
                chits = trace_multi(xmax - 300.0, y)
                lz = next((z for z, lbl, cls in chits if cls == "Landscape"), None)
                has_core_road = any(("Strassen" in lbl or "Fahrbahn" in lbl) and not lbl.startswith("SM_Strassen_") for _, lbl, _ in chits)
                if lz is not None:
                    crossings.append({"x": xmax, "y": round(y,1), "z": round(lz,1), "core_road": has_core_road})
    elif side == "north":
        for i in range(0, nx, 5):
            x = xmin + i * step
            ehits = trace_multi(x, ymin - 300.0)
            if any("SM_Strassen_" in lbl for _, lbl, _ in ehits):
                chits = trace_multi(x, ymin + 300.0)
                lz = next((z for z, lbl, cls in chits if cls == "Landscape"), None)
                has_core_road = any(("Strassen" in lbl or "Fahrbahn" in lbl) and not lbl.startswith("SM_Strassen_") for _, lbl, _ in chits)
                if lz is not None:
                    crossings.append({"x": round(x,1), "y": ymin, "z": round(lz,1), "core_road": has_core_road})
    return crossings

crossings = {
    "west": find_road_crossings("west"),
    "east": find_road_crossings("east"),
    "north": find_road_crossings("north"),
}

data = {
    "landscape_bounds": lb,
    "step_cm": step,
    "west_x": xmin,
    "east_x": xmax,
    "north_y": ymin,
    "south_y": ymax,
    "west": west_profile,
    "east": east_profile,
    "north": north_profile,
    "road_crossings": crossings,
}

out_path = r"D:\SektorC\Assets\Erweiterung_NWO\border_heights_hires.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(data, f)

print("SAVED border_heights_hires.json:",
      "west=", sum(1 for r in west_profile if r[1] is not None), "/", len(west_profile),
      "east=", sum(1 for r in east_profile if r[1] is not None), "/", len(east_profile),
      "north=", sum(1 for r in north_profile if r[1] is not None), "/", len(north_profile))
for k, v in crossings.items():
    both = [c for c in v if c["core_road"]]
    print(f"  crossings {k}: total={len(v)}, with_core_road={len(both)}, sample={both[:3] if both else v[:3]}")

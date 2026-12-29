
import unreal, math

world = unreal.EditorLevelLibrary.get_editor_world()
actors = unreal.EditorLevelLibrary.get_all_level_actors()

def trace_z(x, y, z_hint, ignore):
    res = unreal.SystemLibrary.line_trace_single(
        world,
        unreal.Vector(x, y, z_hint + 1500.0),
        unreal.Vector(x, y, z_hint - 1500.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        False, ignore, unreal.DrawDebugTrace.NONE, True
    )
    if res:
        t = res.to_tuple()
        if t[0]:
            return t[5].z, (t[9].get_actor_label() if t[9] else "None")
    return None, None

print("=== WALL, FENCE, PCG GRASS DEEP CHECK ===")
for target in ["HISM_SM_Mauer_Niedrig", "HISM_SM_Zaunsegment", "SC_PCG_Schlossberg_Gras"]:
    found = [a for a in actors if a.get_actor_label() == target]
    if not found:
        continue
    a = found[0]
    comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    for c in comps:
        m = c.static_mesh
        cnt = c.get_instance_count()
        if not m:
            continue
        bb = m.get_bounding_box()
        mats = [m.get_material(i).get_path_name() if m.get_material(i) else "None" for i in range(m.get_num_sections(0))]
        coll = c.get_collision_enabled()
        print(f"  {target} -> {m.get_name()} cnt={cnt} bb=({bb.min.x:.1f},{bb.min.y:.1f},{bb.min.z:.1f})..({bb.max.x:.1f},{bb.max.y:.1f},{bb.max.z:.1f}) coll={coll}")
        print(f"    mats={mats}")
        if target in ("HISM_SM_Mauer_Niedrig", "HISM_SM_Zaunsegment") and cnt > 0:
            step = max(1, cnt // 120)
            deltas, end_gaps = [], []
            floating = sunk = tilted = end_float = 0
            for idx in range(0, cnt, step):
                tr = c.get_instance_transform(idx, world_space=True)
                loc = tr.translation
                rot = tr.rotation.rotator()
                if abs(rot.pitch) > 0.5 or abs(rot.roll) > 0.5:
                    tilted += 1
                gz, _ = trace_z(loc.x, loc.y, loc.z, [a])
                if gz is not None:
                    d = loc.z - gz
                    deltas.append(d)
                    if d > 10.0: floating += 1
                    elif d < -35.0: sunk += 1
                half_x = max(abs(bb.min.x), abs(bb.max.x)) * tr.scale3d.x
                if half_x > 20.0:
                    rad = math.radians(rot.yaw)
                    fx, fy = math.cos(rad), math.sin(rad)
                    for sign in (-1.0, 1.0):
                        px = loc.x + fx * half_x * sign
                        py = loc.y + fy * half_x * sign
                        gz2, _ = trace_z(px, py, loc.z, [a])
                        if gz2 is not None:
                            g = loc.z - gz2
                            end_gaps.append(g)
                            if g > 12.0: end_float += 1
            if deltas:
                deltas.sort()
                end_gaps.sort()
                print(f"    sample={len(deltas)} tilted={tilted} center_float(>10cm)={floating} sunk(<-35cm)={sunk} min={deltas[0]:.1f} med={deltas[len(deltas)//2]:.1f} max={deltas[-1]:.1f}")
                if end_gaps:
                    print(f"    endpoints={len(end_gaps)} end_float(>12cm)={end_float} end_min={end_gaps[0]:.1f} end_med={end_gaps[len(end_gaps)//2]:.1f} end_max={end_gaps[-1]:.1f}")

print("\n=== LANDSCAPE MASTER MATERIAL PARAMS ===")
ml = unreal.EditorAssetLibrary.load_asset("/Game/SektorC/Materials/M_Landscape_SektorC")
if ml:
    print("  Scalars:", list(unreal.MaterialEditingLibrary.get_scalar_parameter_names(ml)))
    print("  Vectors:", list(unreal.MaterialEditingLibrary.get_vector_parameter_names(ml)))
    print("  Textures:", list(unreal.MaterialEditingLibrary.get_texture_parameter_names(ml)))

print("\n=== PCG GRASS MATERIALS ===")
for mp in ["/Game/SektorC/PCG/M_PCG_Gras", "/Game/SektorC/PCG/MI_PCG_Gras_Kurz", "/Game/SektorC/PCG/MI_PCG_Gras_Lang", "/Game/SektorC/PCG/MI_PCG_Wildkraut"]:
    asset = unreal.EditorAssetLibrary.load_asset(mp)
    if asset:
        print("  Found:", mp, asset.get_class().get_name())

print("\n=== EXISTING REQUISITEN MATERIALS CHECK (snow?) ===")
for mp in ["/Game/SektorC/Props/RQ_Bruchstein_Grau", "/Game/SektorC/Props/RQ_Abdeckplatte_Stein", "/Game/SektorC/Props/RQ_Zaun_Metall"]:
    asset = unreal.EditorAssetLibrary.load_asset(mp)
    if asset:
        print("  PropMat:", mp, asset.get_class().get_name(), "Scalars:", list(unreal.MaterialEditingLibrary.get_scalar_parameter_names(asset)) if asset.get_class().get_name()=="Material" else "MI")


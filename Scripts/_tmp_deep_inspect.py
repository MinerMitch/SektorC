
import unreal, json

world = unreal.EditorLevelLibrary.get_editor_world()
actors = unreal.EditorLevelLibrary.get_all_level_actors()

print("=== ALL ACTORS (non-BreakableProp) ===")
for a in sorted(actors, key=lambda x: x.get_actor_label()):
    cls = a.get_class().get_name()
    if cls == "SektorCBreakableProp":
        continue
    lbl = a.get_actor_label()
    comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    if comps:
        info = ", ".join(f"{c.static_mesh.get_name() if c.static_mesh else 'None'}({c.get_instance_count()})" for c in comps)
        print(f"  {lbl} [{cls}]: {info}")
    else:
        smcs = a.get_components_by_class(unreal.StaticMeshComponent)
        info = ", ".join(f"{c.static_mesh.get_name() if c.static_mesh else 'None'}" for c in smcs[:4])
        print(f"  {lbl} [{cls}]: {info}")

print("\n=== LANDSCAPE MATERIAL PARAMS ===")
mi = unreal.EditorAssetLibrary.load_asset("/Game/SektorC/Materials/MI_Landscape_SektorC")
if mi:
    parent = mi.get_editor_property("parent")
    print("MI:", mi.get_path_name(), "Parent:", parent.get_path_name() if parent else None)
    for sp in mi.get_editor_property("scalar_parameter_values"):
        print("  Scalar:", sp.parameter_info.name, "=", sp.parameter_value)
    for vp in mi.get_editor_property("vector_parameter_values"):
        v = vp.parameter_value
        print(f"  Vector: {vp.parameter_info.name} = ({v.r:.3f},{v.g:.3f},{v.b:.3f},{v.a:.3f})")
    for tp in mi.get_editor_property("texture_parameter_values"):
        t = tp.parameter_value
        print("  Texture:", tp.parameter_info.name, "=", t.get_path_name() if t else None)

print("\n=== WALL, FENCE & PCG GRASS CHECK ===")
for target in ["HISM_SM_Mauer_Niedrig", "HISM_SM_Zaunsegment", "SC_PCG_Schlossberg_Gras"]:
    found = [a for a in actors if a.get_actor_label() == target]
    if not found:
        print(target, "NOT FOUND")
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
        print(f"  {target} -> {m.get_name()} cnt={cnt} bb_min=({bb.min.x:.1f},{bb.min.y:.1f},{bb.min.z:.1f}) bb_max=({bb.max.x:.1f},{bb.max.y:.1f},{bb.max.z:.1f}) coll={coll} mats={mats}")
        if target in ("HISM_SM_Mauer_Niedrig", "HISM_SM_Zaunsegment") and cnt > 0:
            step = max(1, cnt // 100)
            deltas = []
            end_gaps = []
            floating = 0
            sunk = 0
            tilted = 0
            scales = []
            for idx in range(0, cnt, step):
                tr = c.get_instance_transform(idx, world_space=True)
                loc = tr.translation
                rot = tr.rotation.rotator()
                scales.append((round(tr.scale3d.x,2), round(tr.scale3d.y,2), round(tr.scale3d.z,2)))
                if abs(rot.pitch) > 0.5 or abs(rot.roll) > 0.5:
                    tilted += 1
                start = unreal.Vector(loc.x, loc.y, loc.z + 1500.0)
                end = unreal.Vector(loc.x, loc.y, loc.z - 1500.0)
                hit = unreal.SystemLibrary.line_trace_single(
                    world, start, end,
                    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                    False, [a], unreal.DrawDebugTrace.NONE, True
                )
                if hit:
                    d = loc.z - hit.impact_point.z
                    deltas.append(d)
                    if d > 12.0: floating += 1
                    elif d < -35.0: sunk += 1
                # Also check endpoints along local X (half-length)
                half_x = max(abs(bb.min.x), abs(bb.max.x)) * tr.scale3d.x
                if half_x > 20.0:
                    fwd = tr.rotation.get_forward_vector()
                    for sign in (-1.0, 1.0):
                        px = loc.x + fwd.x * half_x * sign
                        py = loc.y + fwd.y * half_x * sign
                        pz = loc.z + fwd.z * half_x * sign
                        h2 = unreal.SystemLibrary.line_trace_single(
                            world, unreal.Vector(px, py, pz + 1500.0), unreal.Vector(px, py, pz - 1500.0),
                            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [a], unreal.DrawDebugTrace.NONE, True
                        )
                        if h2:
                            end_gaps.append(pz - h2.impact_point.z)
            if deltas:
                deltas.sort()
                end_gaps.sort()
                end_float = sum(1 for g in end_gaps if g > 15.0)
                print(f"    sample={len(deltas)} tilted={tilted} center_float(>12cm)={floating} sunk(<-35cm)={sunk} min={deltas[0]:.1f} med={deltas[len(deltas)//2]:.1f} max={deltas[-1]:.1f}")
                if end_gaps:
                    print(f"    endpoints={len(end_gaps)} end_float(>15cm)={end_float} end_min={end_gaps[0]:.1f} end_med={end_gaps[len(end_gaps)//2]:.1f} end_max={end_gaps[-1]:.1f}")
                print(f"    sample_scales={scales[:5]}")


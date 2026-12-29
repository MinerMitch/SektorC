
import unreal, json, math

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
all_actors = eas.get_all_level_actors()

target_labels = [
    "HISM_Schlossberg_v2_Stuetzmauer",
    "HISM_Schlossberg_v2_Mauer_Park",
    "HISM_Schlossberg_v2_Mauer_Vorgarten",
]

wall_data = {}

for lbl in target_labels:
    actor = next((a for a in all_actors if a.get_actor_label() == lbl), None)
    if not actor:
        print(f"MISSING: {lbl}")
        continue
    comp = actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)[0]
    mesh = comp.static_mesh
    bb = mesh.get_bounding_box()
    size = [round(bb.max.x - bb.min.x, 2), round(bb.max.y - bb.min.y, 2), round(bb.max.z - bb.min.z, 2)]
    bmin = [round(bb.min.x, 2), round(bb.min.y, 2), round(bb.min.z, 2)]
    bmax = [round(bb.max.x, 2), round(bb.max.y, 2), round(bb.max.z, 2)]
    mats = [comp.get_material(i).get_path_name() if comp.get_material(i) else "None" for i in range(comp.get_num_materials())]
    col_profile = str(comp.get_collision_profile_name())
    cnt = comp.get_instance_count()
    
    long_axis = 0 if size[0] >= size[1] else 1
    seg_len_base = size[long_axis]
    
    insts = []
    segs = []
    for i in range(cnt):
        t = comp.get_instance_transform(i, True)
        loc = t.translation
        rot = t.rotation.rotator()
        scl = t.scale3d
        if long_axis == 0:
            p0 = t.transform_location(unreal.Vector(bb.min.x, 0.0, 0.0))
            p1 = t.transform_location(unreal.Vector(bb.max.x, 0.0, 0.0))
        else:
            p0 = t.transform_location(unreal.Vector(0.0, bb.min.y, 0.0))
            p1 = t.transform_location(unreal.Vector(0.0, bb.max.y, 0.0))
        segs.append({
            "idx": i,
            "p0": [round(p0.x, 2), round(p0.y, 2), round(p0.z, 2)],
            "p1": [round(p1.x, 2), round(p1.y, 2), round(p1.z, 2)],
            "loc": [round(loc.x, 2), round(loc.y, 2), round(loc.z, 2)],
            "rot": [round(rot.pitch, 2), round(rot.yaw, 2), round(rot.roll, 2)],
            "scl": [round(scl.x, 3), round(scl.y, 3), round(scl.z, 3)],
        })
    
    pitches = [abs(x["rot"][0]) for x in segs]
    rolls = [abs(x["rot"][2]) for x in segs]
    sxs = [x["scl"][0] for x in segs]
    sys_ = [x["scl"][1] for x in segs]
    szs = [x["scl"][2] for x in segs]
    
    z_jumps = []
    for i in range(len(segs)):
        for j in range(i+1, len(segs)):
            best_xy = 1e9
            best_dz = 0.0
            best_pt = None
            for a_pt in (segs[i]["p0"], segs[i]["p1"]):
                for b_pt in (segs[j]["p0"], segs[j]["p1"]):
                    dxy = math.hypot(a_pt[0]-b_pt[0], a_pt[1]-b_pt[1])
                    if dxy < best_xy:
                        best_xy = dxy
                        best_dz = abs(a_pt[2] - b_pt[2])
                        best_pt = a_pt
            if best_xy < 80.0:
                z_jumps.append((round(best_dz,2), round(best_xy,2), i, j, best_pt))
    
    z_jumps.sort(reverse=True)
    gt5 = sum(1 for z in z_jumps if z[0] > 5.0)
    gt10 = sum(1 for z in z_jumps if z[0] > 10.0)
    gt25 = sum(1 for z in z_jumps if z[0] > 25.0)
    gt50 = sum(1 for z in z_jumps if z[0] > 50.0)
    
    print(f"=== {lbl} ===")
    print(f"  mesh={mesh.get_path_name()} count={cnt} col={col_profile}")
    print(f"  bbox min={bmin} max={bmax} size={size} long_axis={'X' if long_axis==0 else 'Y'}")
    print(f"  materials={mats}")
    print(f"  max|pitch|={max(pitches):.2f} max|roll|={max(rolls):.2f} scaleX=[{min(sxs):.2f}..{max(sxs):.2f}] scaleY=[{min(sys_):.2f}..{max(sys_):.2f}] scaleZ=[{min(szs):.2f}..{max(szs):.2f}]")
    print(f"  adjacent_pairs={len(z_jumps)} dz>5cm={gt5} dz>10cm={gt10} dz>25cm={gt25} dz>50cm={gt50}")
    if z_jumps:
        print(f"  TOP 5 Z-jumps:")
        for dz, dxy, i, j, pt in z_jumps[:5]:
            print(f"    dz={dz:6.1f}cm  dxy={dxy:5.1f}cm  seg {i}<->{j}  at {pt}")
    
    wall_data[lbl] = {
        "mesh": mesh.get_path_name(),
        "bmin": bmin, "bmax": bmax, "size": size,
        "long_axis": long_axis,
        "materials": mats,
        "col_profile": col_profile,
        "segs": segs,
        "top_jumps": z_jumps[:10],
    }

with open(r"D:\SektorC\Scripts\ge68\wall_analysis.json", "w", encoding="utf-8") as f:
    json.dump(wall_data, f, indent=2)
print("SAVED wall_analysis.json")

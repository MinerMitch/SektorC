
import unreal, math

meshes = [
    ("Glas", "/Game/SektorC/Map/Gebaeude_v6/SM_Gebaeude_v6_Glas"),
    ("Fassaden_Sockel", "/Game/SektorC/Map/Gebaeude_v6/SM_Gebaeude_v6_Fassaden_Sockel"),
    ("Details_Rinnen", "/Game/SektorC/Map/Gebaeude_v6/SM_Gebaeude_v6_Details_Rinnen"),
    ("Buergersteige", "/Game/SektorC/Map/Strassen_v6/SM_Strassen_Buergersteige_v6"),
]

sm0 = unreal.load_asset(meshes[0][1])
md0 = sm0.get_static_mesh_description(0)
print("MD UV/NORM METHODS:", [m for m in dir(md0) if "uv" in m.lower() or "norm" in m.lower() or "tri" in m.lower()])

for label, mpath in meshes:
    sm = unreal.load_asset(mpath)
    md = sm.get_static_mesh_description(0)
    num_tris = md.get_triangle_count()
    num_pg = md.get_polygon_group_count()
    print(f"\n=== MESH {label}: tris={num_tris}, polyGroups={num_pg} ===")

    step = max(1, num_tris // 3000)
    n_checked = 0
    n_uv_neg_det = 0
    n_uv_pos_det = 0
    n_uv_v_up = 0
    n_uv_v_down = 0
    n_uv_sideways = 0
    n_vertical = 0
    n_up_z = 0
    n_down_z = 0
    # Also check by cardinal normal direction (+X, -X, +Y, -Y)
    dir_stats = {"+X": [0,0], "-X": [0,0], "+Y": [0,0], "-Y": [0,0]} # [pos_det, neg_det]

    for ti in range(0, num_tris, step):
        tid = unreal.TriangleID(ti)
        vis = md.get_triangle_vertex_instances(tid)
        if len(vis) != 3:
            continue
        p0 = md.get_vertex_position(md.get_vertex_instance_vertex(vis[0]))
        p1 = md.get_vertex_position(md.get_vertex_instance_vertex(vis[1]))
        p2 = md.get_vertex_position(md.get_vertex_instance_vertex(vis[2]))
        e1 = p1 - p0
        e2 = p2 - p0
        fn = e1.cross(e2)
        fl = fn.length()
        if fl < 1e-4:
            continue
        fn = fn / fl
        n_checked += 1

        if fn.z > 0.7:
            n_up_z += 1
        elif fn.z < -0.7:
            n_down_z += 1

        uv0 = md.get_vertex_instance_uv(vis[0], 0)
        uv1 = md.get_vertex_instance_uv(vis[1], 0)
        uv2 = md.get_vertex_instance_uv(vis[2], 0)
        du1 = uv1.x - uv0.x
        dv1 = uv1.y - uv0.y
        du2 = uv2.x - uv0.x
        dv2 = uv2.y - uv0.y
        det = du1 * dv2 - dv1 * du2
        if det < -1e-7:
            n_uv_neg_det += 1
        elif det > 1e-7:
            n_uv_pos_det += 1

        if abs(fn.z) < 0.35:
            n_vertical += 1
            if abs(fn.x) >= abs(fn.y):
                k = "+X" if fn.x > 0 else "-X"
            else:
                k = "+Y" if fn.y > 0 else "-Y"
            if det > 1e-7: dir_stats[k][0] += 1
            elif det < -1e-7: dir_stats[k][1] += 1

            if abs(e1.z) >= abs(e2.z) and abs(e1.z) > 1.0:
                dz, du, dv = e1.z, du1, dv1
            elif abs(e2.z) > 1.0:
                dz, du, dv = e2.z, du2, dv2
            else:
                continue
            if abs(du) > abs(dv) * 1.5:
                n_uv_sideways += 1
            elif (dv * dz) > 0:
                n_uv_v_up += 1
            elif (dv * dz) < 0:
                n_uv_v_down += 1

    print(f"  checked={n_checked}, upZ={n_up_z}, downZ={n_down_z}")
    print(f"  UV det: pos={n_uv_pos_det}, neg={n_uv_neg_det} | by dir (pos,neg): {dir_stats}")
    print(f"  vertical={n_vertical}: V_with_+Z={n_uv_v_up}, V_with_-Z={n_uv_v_down}, sideways={n_uv_sideways}")

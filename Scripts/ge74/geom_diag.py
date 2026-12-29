
import unreal, math

# Inspect mesh geometry via StaticMesh.get_static_mesh_description(0)
meshes = [
    ("Glas", "/Game/SektorC/Map/Gebaeude_v6/SM_Gebaeude_v6_Glas"),
    ("Fassaden_Sockel", "/Game/SektorC/Map/Gebaeude_v6/SM_Gebaeude_v6_Fassaden_Sockel"),
    ("Details_Rinnen", "/Game/SektorC/Map/Gebaeude_v6/SM_Gebaeude_v6_Details_Rinnen"),
    ("Buergersteige", "/Game/SektorC/Map/Strassen_v6/SM_Strassen_Buergersteige_v6"),
]

# Also check M_Gebaeude_v6_PBR and M_Strassen_v6_PBR expressions to see how original materials worked
for mp in ["/Game/SektorC/Map/Gebaeude_v6/Materials/M_Gebaeude_v6_PBR", "/Game/SektorC/Map/Strassen_v6/Materials/M_Strassen_v6_PBR"]:
    m = unreal.load_asset(mp)
    if m:
        print(f"ORIG MAT {m.get_name()}: two_sided={m.get_editor_property('two_sided')}, ts_norm={m.get_editor_property('tangent_space_normal')}")

# Test how UE Texture2DSample behaves on NormalTex vs UnpackNormalMap in Custom nodes,
# AND check actual MeshDescription UV/normal stats on a sample of triangles!
for label, mpath in meshes:
    sm = unreal.load_asset(mpath)
    if not sm:
        print("MISSING:", mpath)
        continue
    md = sm.get_static_mesh_description(0)
    if not md:
        print(f"{label}: no StaticMeshDescription")
        continue
    num_tris = md.get_triangle_count()
    num_verts = md.get_vertex_count()
    num_insts = md.get_vertex_instance_count()
    num_pg = md.get_polygon_group_count()
    print(f"\n=== MESH {label}: verts={num_verts}, tris={num_tris}, vis={num_insts}, polyGroups={num_pg} ===")

    # Sample up to 2000 triangles across the mesh to check:
    # 1. Geometric face normal vs vertex normal dot product (are vertex normals inverted relative to winding?)
    # 2. UV orientation: for vertical faces (|nz| < 0.3), does UV.y increase with +Z or -Z? Does UV.x increase with cross(Up, N)?
    # 3. UV winding (det of dUV): positive vs negative (mirrored UVs!)
    step = max(1, num_tris // 2000)
    n_checked = 0
    n_vert_flip = 0
    n_uv_neg_det = 0
    n_uv_pos_det = 0
    n_uv_v_up = 0
    n_uv_v_down = 0
    n_uv_sideways = 0
    n_vertical = 0
    n_up_z = 0
    n_down_z = 0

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
        vn0 = md.get_vertex_instance_normal(vis[0])
        if fn.dot(vn0) < 0:
            n_vert_flip += 1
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
            # Compute dZ/dU and dZ/dV roughly via edge with larger |dZ|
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

    print(f"  checked={n_checked}, vertNorm_vs_faceNorm_flipped={n_vert_flip}, upZ={n_up_z}, downZ={n_down_z}")
    print(f"  UV det: pos={n_uv_pos_det}, neg(mirrored)={n_uv_neg_det}")
    print(f"  vertical={n_vertical}: V_increases_with_+Z(upside_down_in_UE)={n_uv_v_up}, V_increases_with_-Z(right_side_up)={n_uv_v_down}, sideways(U_along_Z)={n_uv_sideways}")

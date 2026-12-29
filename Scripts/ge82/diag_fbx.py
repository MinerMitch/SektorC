
import bpy, bmesh, mathutils, json
from collections import defaultdict, deque

bpy.ops.wm.read_factory_settings(use_empty=True)
fbx_path = r"D:\SektorC\Assets\Gebaeude_v6_Fix\SM_Gebaeude_v6_Fassaden_Sockel.fbx"
bpy.ops.import_scene.fbx(filepath=fbx_path)

report = {"objects": []}
for obj in bpy.data.objects:
    if obj.type != 'MESH':
        continue
    mesh = obj.data
    mats = [m.name if m else None for m in mesh.materials]
    o_info = {
        "name": obj.name,
        "loc": list(obj.location),
        "rot": list(obj.rotation_euler),
        "scale": list(obj.scale),
        "verts": len(mesh.vertices),
        "polys": len(mesh.polygons),
        "materials": mats,
        "uv_layers": [u.name for u in mesh.uv_layers],
        "slot_stats": {},
    }
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    # Group faces by material_index
    faces_by_mat = defaultdict(list)
    for f in bm.faces:
        faces_by_mat[f.material_index].append(f)

    # Analyze each material slot, with deep connected-component analysis for Sandstein_Kirche
    for midx, flist in sorted(faces_by_mat.items()):
        mname = mats[midx] if midx < len(mats) else str(midx)
        # Build connected components within this material slot (by shared vertices)
        fset = set(flist)
        visited = set()
        comps = []
        for f in flist:
            if f in visited:
                continue
            q = deque([f])
            visited.add(f)
            comp = []
            while q:
                cur = q.popleft()
                comp.append(cur)
                for v in cur.verts:
                    for nf in v.link_faces:
                        if nf in fset and nf not in visited:
                            visited.add(nf)
                            q.append(nf)
            comps.append(comp)

        # Compute stats per component
        comp_stats = []
        neg_vol_comps = 0
        neg_vol_faces = 0
        inward_wall_faces = 0
        outward_wall_faces = 0
        for ci, comp in enumerate(comps):
            xs, ys, zs = [], [], []
            for f in comp:
                for v in f.verts:
                    xs.append(v.co.x); ys.append(v.co.y); zs.append(v.co.z)
            bmin = [min(xs), min(ys), min(zs)]
            bmax = [max(xs), max(ys), max(zs)]
            cx = 0.5 * (bmin[0] + bmax[0])
            cy = 0.5 * (bmin[1] + bmax[1])
            cz = 0.5 * (bmin[2] + bmax[2])
            # Signed volume relative to centroid
            cvec = mathutils.Vector((cx, cy, cz))
            svol = 0.0
            in_w = 0
            out_w = 0
            for f in comp:
                n = f.normal
                fc = f.calc_center_median()
                # fan triangulate for signed volume
                v0 = f.verts[0].co - cvec
                for i in range(1, len(f.verts) - 1):
                    v1 = f.verts[i].co - cvec
                    v2 = f.verts[i+1].co - cvec
                    svol += v0.dot(v1.cross(v2)) / 6.0
                # horizontal wall check (|nz| < 0.5)
                if abs(n.z) < 0.5:
                    dxy = (fc.x - cx) * n.x + (fc.y - cy) * n.y
                    if dxy < -1e-4:
                        in_w += 1
                    elif dxy > 1e-4:
                        out_w += 1
            if svol < -1e-3:
                neg_vol_comps += 1
                neg_vol_faces += len(comp)
            inward_wall_faces += in_w
            outward_wall_faces += out_w
            if "Kirche" in str(mname) or len(comp) > 200 or (svol < -1.0 and len(comp) > 10):
                comp_stats.append({
                    "ci": ci,
                    "faces": len(comp),
                    "bmin": [round(x, 2) for x in bmin],
                    "bmax": [round(x, 2) for x in bmax],
                    "height": round(bmax[2] - bmin[2], 2),
                    "svol": round(svol, 2),
                    "in_walls": in_w,
                    "out_walls": out_w,
                })
        o_info["slot_stats"][f"{midx}:{mname}"] = {
            "total_faces": len(flist),
            "num_comps": len(comps),
            "neg_vol_comps": neg_vol_comps,
            "neg_vol_faces": neg_vol_faces,
            "inward_wall_faces": inward_wall_faces,
            "outward_wall_faces": outward_wall_faces,
            "notable_comps": comp_stats[:30],
        }
    bm.free()
    report["objects"].append(o_info)

print("BLENDER_DIAG_JSON:" + json.dumps(report, indent=2))

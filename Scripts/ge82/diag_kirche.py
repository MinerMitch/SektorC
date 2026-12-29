
import bpy, bmesh, mathutils, json
from collections import deque

bpy.ops.wm.read_factory_settings(use_empty=True)
fbx_path = r"D:\SektorC\Assets\Gebaeude_v6_Fix\SM_Gebaeude_v6_Fassaden_Sockel.fbx"
bpy.ops.import_scene.fbx(filepath=fbx_path)

obj = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mesh = obj.data
bm = bmesh.new()
bm.from_mesh(mesh)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()

# Find slot index for MAT_Sandstein_Kirche
mats = [m.name if m else "" for m in mesh.materials]
k_idx = mats.index("MAT_Sandstein_Kirche")
k_faces = [f for f in bm.faces if f.material_index == k_idx]

# Connected components by vertex sharing (original topology)
fset = set(k_faces)
visited = set()
comps = []
for f in k_faces:
    if f in visited: continue
    q = deque([f]); visited.add(f); comp = []
    while q:
        cur = q.popleft(); comp.append(cur)
        for v in cur.verts:
            for nf in v.link_faces:
                if nf in fset and nf not in visited:
                    visited.add(nf); q.append(nf)
    comps.append(comp)

# Print summary of components with > 2 faces, and overall bounding box of all Kirche faces
xs = [v.co.x for f in k_faces for v in f.verts]
ys = [v.co.y for f in k_faces for v in f.verts]
zs = [v.co.z for f in k_faces for v in f.verts]
print("KIRCHE ALL BBOX:", [round(min(xs),2), round(min(ys),2), round(min(zs),2)], "->", [round(max(xs),2), round(max(ys),2), round(max(zs),2)])
print("TOTAL KIRCHE FACES:", len(k_faces), "TOTAL COMPS:", len(comps))

multi = []
single_quads = []
for ci, comp in enumerate(comps):
    cxs = [v.co.x for f in comp for v in f.verts]
    cys = [v.co.y for f in comp for v in f.verts]
    czs = [v.co.z for f in comp for v in f.verts]
    bmin = [min(cxs), min(cys), min(czs)]
    bmax = [max(cxs), max(cys), max(czs)]
    cx, cy, cz = 0.5*(bmin[0]+bmax[0]), 0.5*(bmin[1]+bmax[1]), 0.5*(bmin[2]+bmax[2])
    cvec = mathutils.Vector((cx, cy, cz))
    svol = 0.0
    in_w = 0; out_w = 0; up_f = 0; down_f = 0
    for f in comp:
        n = f.normal
        fc = f.calc_center_median()
        v0 = f.verts[0].co - cvec
        for i in range(1, len(f.verts)-1):
            svol += v0.dot((f.verts[i].co - cvec).cross(f.verts[i+1].co - cvec)) / 6.0
        if abs(n.z) < 0.5:
            dxy = (fc.x - cx)*n.x + (fc.y - cy)*n.y
            if dxy < -1e-4: in_w += 1
            elif dxy > 1e-4: out_w += 1
        elif n.z > 0.5: up_f += 1
        else: down_f += 1
    if len(comp) > 2:
        multi.append({
            "ci": ci, "faces": len(comp),
            "bmin": [round(x,2) for x in bmin], "bmax": [round(x,2) for x in bmax],
            "svol": round(svol, 2), "in_w": in_w, "out_w": out_w, "up": up_f, "down": down_f
        })
    else:
        single_quads.append((bmin, bmax, comp))

print("MULTI-FACE COMPS (>2 faces):", json.dumps(multi, indent=2))
print("2-FACE (QUAD) COMPS COUNT:", len(single_quads))

# Check if single_quads are welded when we merge vertices by distance (1mm) on a temporary copy
bm2 = bmesh.new()
bm2.from_mesh(mesh)
# Keep only kirche faces in bm2
to_del = [f for f in bm2.faces if f.material_index != k_idx]
bmesh.ops.delete(bm2, geom=to_del, context='FACES')
bmesh.ops.remove_doubles(bm2, verts=bm2.verts, dist=0.01)
bm2.faces.ensure_lookup_table()

visited2 = set()
welded_comps = []
for f in bm2.faces:
    if f in visited2: continue
    q = deque([f]); visited2.add(f); comp = []
    while q:
        cur = q.popleft(); comp.append(cur)
        for v in cur.verts:
            for nf in v.link_faces:
                if nf not in visited2:
                    visited2.add(nf); q.append(nf)
    welded_comps.append(comp)

w_info = []
for ci, comp in enumerate(welded_comps):
    cxs = [v.co.x for f in comp for v in f.verts]
    cys = [v.co.y for f in comp for v in f.verts]
    czs = [v.co.z for f in comp for v in f.verts]
    bmin = [min(cxs), min(cys), min(czs)]
    bmax = [max(cxs), max(cys), max(czs)]
    cx, cy, cz = 0.5*(bmin[0]+bmax[0]), 0.5*(bmin[1]+bmax[1]), 0.5*(bmin[2]+bmax[2])
    cvec = mathutils.Vector((cx, cy, cz))
    svol = 0.0
    in_w = 0; out_w = 0
    for f in comp:
        n = f.normal
        fc = f.calc_center_median()
        v0 = f.verts[0].co - cvec
        for i in range(1, len(f.verts)-1):
            svol += v0.dot((f.verts[i].co - cvec).cross(f.verts[i+1].co - cvec)) / 6.0
        if abs(n.z) < 0.5:
            dxy = (fc.x - cx)*n.x + (fc.y - cy)*n.y
            if dxy < -1e-4: in_w += 1
            elif dxy > 1e-4: out_w += 1
    w_info.append({
        "ci": ci, "faces": len(comp),
        "bmin": [round(x,2) for x in bmin], "bmax": [round(x,2) for x in bmax],
        "svol": round(svol, 2), "in_w": in_w, "out_w": out_w
    })
print("WELDED KIRCHE COMPS:", json.dumps(w_info, indent=2))
bm.free()
bm2.free()

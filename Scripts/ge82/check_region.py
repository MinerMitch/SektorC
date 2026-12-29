
import bpy, bmesh, mathutils, json
from collections import deque

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"D:\SektorC\Assets\Gebaeude_v6_Fix\SM_Gebaeude_v6_Fassaden_Sockel.fbx")
obj = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mesh = obj.data
mats = [m.name if m else "" for m in mesh.materials]
bm = bmesh.new()
bm.from_mesh(mesh)

# Check all faces near the church bbox X=[105..180], Y=[215..252] across ALL material slots
by_mat = {}
for f in bm.faces:
    c = f.calc_center_median()
    if 105.0 <= c.x <= 180.0 and 215.0 <= c.y <= 252.0:
        m = mats[f.material_index]
        by_mat.setdefault(m, []).append(f)

summary = {}
for m, flist in by_mat.items():
    fset = set(flist)
    visited = set()
    neg = 0; pos = 0; zero = 0
    for f in flist:
        if f in visited: continue
        q = deque([f]); visited.add(f); comp = []
        while q:
            cur = q.popleft(); comp.append(cur)
            for v in cur.verts:
                for nf in v.link_faces:
                    if nf in fset and nf not in visited:
                        visited.add(nf); q.append(nf)
        if len(comp) >= 4:
            cxs = [v.co.x for ff in comp for v in ff.verts]
            cys = [v.co.y for ff in comp for v in ff.verts]
            czs = [v.co.z for ff in comp for v in ff.verts]
            cvec = mathutils.Vector((0.5*(min(cxs)+max(cxs)), 0.5*(min(cys)+max(cys)), 0.5*(min(czs)+max(czs))))
            svol = 0.0
            for ff in comp:
                v0 = ff.verts[0].co - cvec
                for i in range(1, len(ff.verts)-1):
                    svol += v0.dot((ff.verts[i].co - cvec).cross(ff.verts[i+1].co - cvec)) / 6.0
            if svol < -1e-3: neg += len(comp)
            elif svol > 1e-3: pos += len(comp)
            else: zero += len(comp)
        else:
            zero += len(comp)
    summary[m] = {"faces": len(flist), "neg_vol_faces": neg, "pos_vol_faces": pos, "other_faces": zero}

print("KIRCHE_REGION_ALL_MATS:", json.dumps(summary, indent=2))
bm.free()

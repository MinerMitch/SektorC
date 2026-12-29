
import bpy, bmesh, mathutils, os, json
from collections import deque

bpy.ops.wm.read_factory_settings(use_empty=True)
in_fbx = r"D:\SektorC\Assets\Gebaeude_v6_Fix\SM_Gebaeude_v6_Fassaden_Sockel.fbx"
out_dir = r"D:\SektorC\Generated\Gebaeude_Photoreal"
os.makedirs(out_dir, exist_ok=True)
out_fbx = os.path.join(out_dir, "SM_Gebaeude_v6_Fassaden_Sockel_Fixed.fbx")

bpy.ops.import_scene.fbx(filepath=in_fbx)
obj = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mesh = obj.data
mats = [m.name if m else "" for m in mesh.materials]

bm = bmesh.new()
bm.from_mesh(mesh)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()

def fix_neg_vol_boxes(faces_subset, label):
    fset = set(faces_subset)
    visited = set()
    flipped_comps = 0
    flipped_faces = 0
    details = []
    for f in faces_subset:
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
        if len(comp) < 4:
            continue
        cxs = [v.co.x for ff in comp for v in ff.verts]
        cys = [v.co.y for ff in comp for v in ff.verts]
        czs = [v.co.z for ff in comp for v in ff.verts]
        bmin = [min(cxs), min(cys), min(czs)]
        bmax = [max(cxs), max(cys), max(czs)]
        cvec = mathutils.Vector((0.5*(bmin[0]+bmax[0]), 0.5*(bmin[1]+bmax[1]), 0.5*(bmin[2]+bmax[2])))
        svol = 0.0
        for ff in comp:
            v0 = ff.verts[0].co - cvec
            for i in range(1, len(ff.verts)-1):
                svol += v0.dot((ff.verts[i].co - cvec).cross(ff.verts[i+1].co - cvec)) / 6.0
        if svol < -1e-3:
            bmesh.ops.reverse_faces(bm, faces=comp, flip_multires=False)
            flipped_comps += 1
            flipped_faces += len(comp)
            # Re-verify signed volume and outward wall normals
            bm.normal_update()
            svol_after = 0.0
            in_w = 0; out_w = 0
            for ff in comp:
                ff.normal_update()
                n = ff.normal
                fc = ff.calc_center_median()
                v0 = ff.verts[0].co - cvec
                for i in range(1, len(ff.verts)-1):
                    svol_after += v0.dot((ff.verts[i].co - cvec).cross(ff.verts[i+1].co - cvec)) / 6.0
                if abs(n.z) < 0.5:
                    dxy = (fc.x - cvec.x)*n.x + (fc.y - cvec.y)*n.y
                    if dxy < -1e-4: in_w += 1
                    elif dxy > 1e-4: out_w += 1
            if label == "MAT_Sandstein_Kirche":
                details.append({
                    "faces": len(comp),
                    "bmin": [round(x,2) for x in bmin],
                    "bmax": [round(x,2) for x in bmax],
                    "svol_before": round(svol, 2),
                    "svol_after": round(svol_after, 2),
                    "in_w_after": in_w,
                    "out_w_after": out_w,
                })
    return {"label": label, "flipped_comps": flipped_comps, "flipped_faces": flipped_faces, "details": details}

k_idx = mats.index("MAT_Sandstein_Kirche")
g_idx = mats.index("MAT_Sandstein_Gesims")

k_faces = [f for f in bm.faces if f.material_index == k_idx]
g_kirche_faces = [
    f for f in bm.faces
    if f.material_index == g_idx
    and 105.0 <= f.calc_center_median().x <= 180.0
    and 215.0 <= f.calc_center_median().y <= 252.0
]

res_k = fix_neg_vol_boxes(k_faces, "MAT_Sandstein_Kirche")
res_g = fix_neg_vol_boxes(g_kirche_faces, "MAT_Sandstein_Gesims_KircheRegion")

bm.normal_update()
bm.to_mesh(mesh)
bm.free()
mesh.update()

# Export FBX preserving exact axis/scale/material slots/UVs
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active = obj

bpy.ops.export_scene.fbx(
    filepath=out_fbx,
    use_selection=True,
    global_scale=1.0,
    apply_unit_scale=True,
    apply_scale_options='FBX_SCALE_NONE',
    use_space_transform=True,
    bake_space_transform=False,
    object_types={'MESH'},
    use_mesh_modifiers=False,
    mesh_smooth_type='FACE',
    use_tspace=False,
    add_leaf_bones=False,
    bake_anim=False,
    axis_forward='-Z',
    axis_up='Y',
)

print("BLENDER_FIX_JSON:" + json.dumps({
    "out_fbx": out_fbx,
    "out_bytes": os.path.getsize(out_fbx),
    "kirche": res_k,
    "gesims_kirche": res_g,
}, indent=2))

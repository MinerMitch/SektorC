
import bpy, bmesh, os, glob, math, random, json
from mathutils import Vector

IN_DIR = r"D:\SektorC\Assets\Foliage_UltraHD\models"
OUT_DIR = r"D:\SektorC\Assets\Foliage_UltraHD\models_winter"
os.makedirs(OUT_DIR, exist_ok=True)

# Per-species winter twig parameters
# mode: "conifer" keeps needle cards + renames slot; "deciduous" removes leaf cards + adds fine 3D winter sub-twigs
SPECIES_CFG = {
    "SM_Baum_Birke":        {"mode": "deciduous", "num_twigs": 260, "len_min": 0.28, "len_max": 0.58, "rad": 0.008, "droop": 0.28, "up": 0.10, "forks": 2},
    "SM_Baum_Jung_Klein":   {"mode": "deciduous", "num_twigs": 180, "len_min": 0.18, "len_max": 0.36, "rad": 0.007, "droop": 0.02, "up": 0.35, "forks": 2},
    "SM_Baum_Kastanie":     {"mode": "deciduous", "num_twigs": 260, "len_min": 0.28, "len_max": 0.55, "rad": 0.011, "droop": 0.04, "up": 0.28, "forks": 2},
    "SM_Baum_Kiefer":       {"mode": "conifer",   "needle_rename": {"M_Nadel_Kiefer_Sommer": "M_Nadel_Kiefer_Winter"}},
    "SM_Baum_Laub_Gross":   {"mode": "deciduous", "num_twigs": 260, "len_min": 0.28, "len_max": 0.56, "rad": 0.010, "droop": 0.04, "up": 0.30, "forks": 2},
    "SM_Baum_Laub_Schlank": {"mode": "deciduous", "num_twigs": 240, "len_min": 0.22, "len_max": 0.44, "rad": 0.008, "droop": 0.02, "up": 0.45, "forks": 2},
    "SM_Baum_Linde":        {"mode": "deciduous", "num_twigs": 260, "len_min": 0.26, "len_max": 0.52, "rad": 0.009, "droop": 0.06, "up": 0.25, "forks": 2},
    "SM_Baum_Nadel_Fichte": {"mode": "conifer",   "needle_rename": {"M_Nadel_Sommer": "M_Nadel_Winter"}},
    "SM_Baum_Obstbaum":     {"mode": "deciduous", "num_twigs": 200, "len_min": 0.20, "len_max": 0.40, "rad": 0.008, "droop": 0.04, "up": 0.32, "forks": 2},
    "SM_Baum_Pappel":       {"mode": "deciduous", "num_twigs": 220, "len_min": 0.25, "len_max": 0.50, "rad": 0.009, "droop": -0.15, "up": 0.72, "forks": 2},
    "SM_Baum_Weide":        {"mode": "deciduous", "num_twigs": 360, "len_min": 0.55, "len_max": 1.15, "rad": 0.007, "droop": 0.85, "up": -0.35, "forks": 2},
    "SM_Gebuesch_Niedrig":  {"mode": "deciduous", "num_twigs": 280, "len_min": 0.20, "len_max": 0.42, "rad": 0.006, "droop": 0.05, "up": 0.40, "forks": 2},
}

def add_tapered_twig(bm, uv_layer, mat_idx, p0, direction, length, r0, r1, segs=3, sides=3, droop=0.0, rng=None):
    """Add a 3D tapered curved twig tube to bmesh with UVs."""
    pts = [p0.copy()]
    d = direction.normalized()
    step = length / segs
    for i in range(1, segs + 1):
        t = i / segs
        jitter = Vector((rng.uniform(-0.18, 0.18), rng.uniform(-0.18, 0.18), rng.uniform(-0.12, 0.12)))
        d = (d + jitter * 0.4 + Vector((0.0, 0.0, -droop * 0.55 * t))).normalized()
        pts.append(pts[-1] + d * step)

    rings = []
    for i, p in enumerate(pts):
        t = i / segs
        r = r0 * (1.0 - t) + r1 * t
        if i == 0:
            tang = (pts[1] - pts[0]).normalized()
        elif i == segs:
            tang = (pts[-1] - pts[-2]).normalized()
        else:
            tang = (pts[i+1] - pts[i-1]).normalized()
        ref = Vector((1.0, 0.0, 0.0)) if abs(tang.x) < 0.85 else Vector((0.0, 1.0, 0.0))
        u = tang.cross(ref).normalized()
        v = tang.cross(u).normalized()
        ring = []
        for s in range(sides):
            ang = 2.0 * math.pi * s / sides
            offset = (u * math.cos(ang) + v * math.sin(ang)) * r
            ring.append(bm.verts.new(p + offset))
        rings.append(ring)

    for i in range(segs):
        r_a = rings[i]
        r_b = rings[i+1]
        v0 = i / segs
        v1 = (i + 1) / segs
        for s in range(sides):
            sn = (s + 1) % sides
            try:
                f = bm.faces.new((r_a[s], r_a[sn], r_b[sn], r_b[s]))
                f.material_index = mat_idx
                f.smooth = True
                u0 = s / sides
                u1 = (s + 1) / sides
                f.loops[0][uv_layer].uv = (u0, v0)
                f.loops[1][uv_layer].uv = (u1, v0)
                f.loops[2][uv_layer].uv = (u1, v1)
                f.loops[3][uv_layer].uv = (u0, v1)
            except ValueError:
                pass
    return pts

def is_leaf_slot(name):
    return name.startswith("M_Laub_") or name.startswith("M_Gebuesch_")

summary = []
files = sorted(glob.glob(os.path.join(IN_DIR, "SM_*_Sommer.fbx")))

for idx, fpath in enumerate(files):
    fname = os.path.basename(fpath)
    base = fname.replace("_Sommer.fbx", "")
    cfg = SPECIES_CFG[base]
    out_name = base + "_Winter.fbx"
    out_path = os.path.join(OUT_DIR, out_name)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fpath)
    objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    assert len(objs) == 1, f"Expected 1 mesh in {fname}, got {len(objs)}"
    obj = objs[0]
    obj.name = base + "_Winter"
    obj.data.name = base + "_Winter"
    me = obj.data

    rng = random.Random(1000 + idx * 97)

    if cfg["mode"] == "conifer":
        # Keep 100% of UltraHD trunk, branches & conifer needle cards; rename needle slot to Winter
        for mat in me.materials:
            if mat and mat.name in cfg["needle_rename"]:
                mat.name = cfg["needle_rename"][mat.name]
        # Compute stats
        tris = sum(max(1, len(p.vertices) - 2) for p in me.polygons)
        slots = [m.name for m in me.materials if m]
    else:
        # Deciduous / Shrub:
        # 1. Identify leaf material indices
        leaf_mat_indices = set()
        twig_mat_idx = None
        for i, mat in enumerate(me.materials):
            if mat and is_leaf_slot(mat.name):
                leaf_mat_indices.add(i)
            elif mat and mat.name == "M_Zweige_Winter":
                twig_mat_idx = i

        # Ensure M_Zweige_Winter material slot exists
        if twig_mat_idx is None:
            m_twig = bpy.data.materials.new(name="M_Zweige_Winter")
            me.materials.append(m_twig)
            twig_mat_idx = len(me.materials) - 1

        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        uv_layer = bm.loops.layers.uv.verify()

        # Collect anchor points from leaf faces (they sit right on the outer branch tips)
        leaf_faces = [f for f in bm.faces if f.material_index in leaf_mat_indices]
        bark_verts = [v.co.copy() for v in bm.verts if any(f.material_index not in leaf_mat_indices for f in v.link_faces)]
        canopy_center = Vector((0.0, 0.0, 0.0))
        if leaf_faces:
            for f in leaf_faces:
                canopy_center += f.calc_center_median()
            canopy_center /= len(leaf_faces)

        # Sample anchors from leaf faces, snapping each anchor slightly inward toward canopy_center
        # so every twig visually grows out of the existing UltraHD outer branches
        anchors = []
        if leaf_faces:
            step = max(1, len(leaf_faces) // cfg["num_twigs"])
            sampled = leaf_faces[::step][:cfg["num_twigs"]]
            for f in sampled:
                c = f.calc_center_median()
                out_dir = (c - canopy_center)
                if out_dir.length < 1e-4:
                    out_dir = Vector((rng.uniform(-1,1), rng.uniform(-1,1), 0.5))
                out_dir.normalize()
                # Pull start slightly inward toward branch tip
                start_p = c - out_dir * rng.uniform(0.06, 0.16)
                anchors.append((start_p, out_dir))

        # Delete summer leaf faces
        bmesh.ops.delete(bm, geom=leaf_faces, context='FACES')

        # Add fine 3D winter twigs + sub-forks
        for start_p, out_dir in anchors:
            t_dir = (out_dir + Vector((rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), cfg["up"] + rng.uniform(-0.15, 0.25)))).normalized()
            t_len = rng.uniform(cfg["len_min"], cfg["len_max"])
            r0 = cfg["rad"] * rng.uniform(0.85, 1.25)
            r1 = r0 * 0.28
            pts = add_tapered_twig(bm, uv_layer, twig_mat_idx, start_p, t_dir, t_len, r0, r1, segs=3, sides=3, droop=cfg["droop"], rng=rng)

            # Add 1-2 delicate side forks
            for fk in range(cfg["forks"]):
                if len(pts) < 3:
                    continue
                fp = pts[1 + (fk % (len(pts) - 2))]
                f_dir = (t_dir + Vector((rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), cfg["up"] * 0.6 + rng.uniform(-0.2, 0.35)))).normalized()
                f_len = t_len * rng.uniform(0.45, 0.72)
                add_tapered_twig(bm, uv_layer, twig_mat_idx, fp, f_dir, f_len, r0 * 0.62, r1 * 0.7, segs=2, sides=3, droop=cfg["droop"] * 0.9, rng=rng)

        # Clean up loose vertices
        loose_verts = [v for v in bm.verts if len(v.link_faces) == 0]
        if loose_verts:
            bmesh.ops.delete(bm, geom=loose_verts, context='VERTS')

        bm.to_mesh(me)
        bm.free()

        # Remove unused summer leaf material slots cleanly
        used_indices = sorted(set(p.material_index for p in me.polygons))
        old_to_new = {old: new for new, old in enumerate(used_indices)}
        kept_mats = [me.materials[i] for i in used_indices]
        new_mat_indices = [old_to_new[p.material_index] for p in me.polygons]
        me.materials.clear()
        for m in kept_mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", new_mat_indices)

        me.update()
        tris = sum(max(1, len(p.vertices) - 2) for p in me.polygons)
        slots = [m.name for m in me.materials if m]

    # Export binary FBX with exact same unit scale & axes as UE expects
    bpy.ops.export_scene.fbx(
        filepath=out_path,
        use_selection=False,
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_NONE',
        axis_forward='-Z',
        axis_up='Y',
        object_types={'MESH'},
        use_mesh_modifiers=True,
        mesh_smooth_type='FACE',
        add_leaf_bones=False,
        path_mode='AUTO',
    )

    fsize = os.path.getsize(out_path)
    pts_bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    zmin = round(min(p.z for p in pts_bb), 3)
    zmax = round(max(p.z for p in pts_bb), 3)
    summary.append({
        "file": out_name,
        "kb": round(fsize / 1024.0, 1),
        "tris": tris,
        "verts": len(me.vertices),
        "z": [zmin, zmax],
        "slots": slots,
    })

print("GEN_WINTER_START")
print(json.dumps(summary, indent=2))
print("GEN_WINTER_END")



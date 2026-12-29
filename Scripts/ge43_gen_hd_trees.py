import math, random, os, json

OUT_DIR = r"D:\SektorC\Assets\Foliage_HD"
os.makedirs(OUT_DIR, exist_ok=True)

with open(r"D:\SektorC\Scripts\ge43_sommer_info.json", "r", encoding="utf-8") as f:
    SOMMER_INFO = {item["name"]: item for item in json.load(f)}

def norm(v):
    l = math.sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2])
    return (v[0]/l, v[1]/l, v[2]/l) if l > 1e-8 else (0.0, 0.0, 1.0)

def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

def add(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def mul(a, s): return (a[0]*s, a[1]*s, a[2]*s)

class MeshBuilder:
    def __init__(self, slot_names):
        self.slot_names = slot_names
        self.verts = []
        self.uvs = []
        self.norms = []
        self.faces_by_slot = {s: [] for s in slot_names}

    def add_tube(self, points, radii, segs, slot_name, uv_v_scale=1.0/140.0, flare_root=False):
        """Sweeps a tapered circular tube along 3D polyline points with cylindrical UVs."""
        n_pts = len(points)
        if n_pts < 2:
            return
        ring_starts = []
        arc = 0.0
        prev_u_vec = None
        for i in range(n_pts):
            p = points[i]
            if i > 0:
                d = sub(p, points[i-1])
                arc += math.sqrt(d[0]*d[0] + d[1]*d[1] + d[2]*d[2])
            if i == 0:
                t = norm(sub(points[1], points[0]))
            elif i == n_pts - 1:
                t = norm(sub(points[-1], points[-2]))
            else:
                t = norm(sub(points[i+1], points[i-1]))

            # Build orthonormal frame (u_vec, v_vec) perpendicular to tangent t
            ref = (1.0, 0.0, 0.0) if abs(t[0]) < 0.85 else (0.0, 1.0, 0.0)
            if prev_u_vec is not None:
                # Parallel transport to minimize twist
                dot_tu = t[0]*prev_u_vec[0] + t[1]*prev_u_vec[1] + t[2]*prev_u_vec[2]
                proj = sub(prev_u_vec, mul(t, dot_tu))
                if proj[0]*proj[0] + proj[1]*proj[1] + proj[2]*proj[2] > 1e-6:
                    u_vec = norm(proj)
                else:
                    u_vec = norm(cross(t, ref))
            else:
                u_vec = norm(cross(t, ref))
            v_vec = norm(cross(t, u_vec))
            prev_u_vec = u_vec

            r = radii[i]
            ring_starts.append(len(self.verts) + 1)
            for s in range(segs + 1):
                ang = 2.0 * math.pi * s / segs
                ca, sa = math.cos(ang), math.sin(ang)
                rad_mod = 1.0
                if flare_root and i == 0:
                    rad_mod = 1.25 + 0.18 * math.sin(5.0 * ang)
                elif flare_root and i == 1:
                    rad_mod = 1.06 + 0.06 * math.sin(5.0 * ang)
                nvec = norm(add(mul(u_vec, ca), mul(v_vec, sa)))
                pos = add(p, mul(nvec, r * rad_mod))
                self.verts.append(pos)
                self.uvs.append((s / segs * 2.0, arc * uv_v_scale))
                self.norms.append(nvec)

        f_list = self.faces_by_slot[slot_name]
        stride = segs + 1
        for i in range(n_pts - 1):
            r0 = ring_starts[i]
            r1 = ring_starts[i+1]
            for s in range(segs):
                a = r0 + s
                b = r0 + s + 1
                c = r1 + s
                d = r1 + s + 1
                f_list.append((a, b, d))
                f_list.append((a, d, c))

    def add_leaf_cluster(self, center, radius, canopy_center, rng, slot_name, droop=0.0, flat_ratio=0.72, num_fronds=3):
        """Adds an organic 3D multi-angled ruffled leaf-frond cluster (no blocky spheres!)."""
        f_list = self.faces_by_slot[slot_name]
        # Outward canopy normal for soft Lumen GI & VSM shading
        out_n = norm(add(sub(center, canopy_center), (0.0, 0.0, radius * 0.6)))

        for k in range(num_fronds):
            yaw = (2.0 * math.pi * k / num_fronds) + rng.uniform(-0.4, 0.4)
            pitch = rng.uniform(-0.45, 0.45) - droop * 0.5
            cy, sy = math.cos(yaw), math.sin(yaw)
            cp, sp = math.cos(pitch), math.sin(pitch)

            # Local frond axes
            ax_u = (cy * cp, sy * cp, sp)
            ax_v = (-sy, cy, 0.0)
            ax_w = norm(cross(ax_u, ax_v))

            rx = radius * rng.uniform(0.85, 1.25)
            ry = radius * flat_ratio * rng.uniform(0.75, 1.15)
            cup = radius * rng.uniform(0.14, 0.28)
            droop_z = -droop * radius * rng.uniform(0.6, 1.2)

            # 5-vertex cupped organic diamond-frond (center raised + 4 perimeter points) -> 4 triangles per frond!
            # Center vertex
            c_pos = add(center, add(mul(ax_w, cup), (0.0, 0.0, droop_z * 0.25)))
            # 4 perimeter vertices
            p0 = add(center, add(mul(ax_u, rx), (0.0, 0.0, droop_z)))
            p1 = add(center, add(mul(ax_v, ry), (0.0, 0.0, droop_z * 0.5)))
            p2 = add(center, add(mul(ax_u, -rx * 0.85), (0.0, 0.0, droop_z * 0.2)))
            p3 = add(center, add(mul(ax_v, -ry), (0.0, 0.0, droop_z * 0.5)))

            # Blend frond normal with canopy outward normal for rich natural shading
            n_c = norm(add(mul(out_n, 0.65), mul(ax_w, 0.35)))
            n0 = norm(add(mul(out_n, 0.55), mul(ax_u, 0.45)))
            n1 = norm(add(mul(out_n, 0.55), mul(ax_v, 0.45)))
            n2 = norm(add(mul(out_n, 0.55), mul(ax_u, -0.45)))
            n3 = norm(add(mul(out_n, 0.55), mul(ax_v, -0.45)))

            bi = len(self.verts) + 1
            pts = [
                (c_pos, (0.5, 0.5), n_c),
                (p0, (1.0, 0.5), n0),
                (p1, (0.5, 1.0), n1),
                (p2, (0.0, 0.5), n2),
                (p3, (0.5, 0.0), n3),
            ]
            for pos, uv, nrm in pts:
                self.verts.append(pos)
                self.uvs.append(uv)
                self.norms.append(nrm)

            # 4 double-checkable outward triangles
            f_list.append((bi, bi+1, bi+2))
            f_list.append((bi, bi+2, bi+3))
            f_list.append((bi, bi+3, bi+4))
            f_list.append((bi, bi+4, bi+1))

    def write_obj(self, path, name):
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# SektorC HD Multi-Branch Tree: {name}\n")
            f.write(f"o {name}\n")
            for x, y, z in self.verts:
                f.write(f"v {x:.3f} {y:.3f} {z:.3f}\n")
            for u, v in self.uvs:
                f.write(f"vt {u:.4f} {v:.4f}\n")
            for nx, ny, nz in self.norms:
                f.write(f"vn {nx:.4f} {ny:.4f} {nz:.4f}\n")
            total_tris = 0
            for s in self.slot_names:
                faces = self.faces_by_slot[s]
                if not faces:
                    continue
                f.write(f"usemtl {s}\n")
                for a, b, c in faces:
                    f.write(f"f {a}/{a}/{a} {b}/{b}/{b} {c}/{c}/{c}\n")
                total_tris += len(faces)
        return len(self.verts), total_tris


def make_branch_curve(start, direction, length, r_start, r_end, steps, rng, droop=0.0, curve_up=0.15):
    pts = [start]
    rads = [r_start]
    cur = start
    d = norm(direction)
    step_len = length / steps
    for i in range(1, steps + 1):
        t = i / steps
        # Organic wobble + gravity/phototropism
        wx = rng.uniform(-0.18, 0.18)
        wy = rng.uniform(-0.18, 0.18)
        wz = curve_up * (1.0 - t) - droop * (t * 1.4) + rng.uniform(-0.08, 0.08)
        d = norm((d[0] + wx * 0.45, d[1] + wy * 0.45, d[2] + wz * 0.45))
        cur = add(cur, mul(d, step_len))
        pts.append(cur)
        rads.append(r_start * (1.0 - t) + r_end * t)
    return pts, rads


def build_deciduous_tree(name, seed, spec):
    info = SOMMER_INFO[name]
    slot_names = [m["slot_name"] for m in info["materials"]]
    mb = MeshBuilder(slot_names)
    rng = random.Random(seed)

    H = info["max"][2]
    minZ = info["min"][2]
    R_crown = 0.5 * (info["size"][0] + info["size"][1]) * 0.48

    bark_slot = slot_names[0]
    # Handle Birke special case: slot 1 is M_Zweige_Winter, slot 2 is Leaf
    if len(slot_names) == 3 and "Zweige" in slot_names[1]:
        twig_slot = slot_names[1]
        leaf_dark = slot_names[2]
        leaf_light = slot_names[2]
    elif len(slot_names) == 3:
        twig_slot = bark_slot
        # Identify light vs dark leaf slot
        if "Hell" in slot_names[1] or "Gruen" in slot_names[1]:
            leaf_light, leaf_dark = slot_names[1], slot_names[2]
        else:
            leaf_dark, leaf_light = slot_names[1], slot_names[2]
    else:
        twig_slot = bark_slot
        leaf_dark = slot_names[1]
        leaf_light = slot_names[1]

    trunk_r = spec["trunk_r"]
    crown_start_frac = spec["crown_start"]
    num_limbs = spec["limbs"]
    sub_per_limb = spec["sub_limbs"]
    cluster_r = spec["cluster_r"]
    clusters_per_tip = spec["clusters_per_tip"]
    droop = spec.get("droop", 0.0)
    limb_pitch_min, limb_pitch_max = spec["limb_pitch"]
    canopy_center = (0.0, 0.0, H * (crown_start_frac + (1.0 - crown_start_frac) * 0.55))

    # 1. Main Trunk (from minZ up to ~0.78*H)
    trunk_top = H * spec.get("trunk_top", 0.76)
    trunk_steps = 8
    t_pts = []
    t_rads = []
    bend_x = rng.uniform(-1.0, 1.0) * trunk_r * 0.8
    bend_y = rng.uniform(-1.0, 1.0) * trunk_r * 0.8
    for i in range(trunk_steps + 1):
        u = i / trunk_steps
        z = minZ + (trunk_top - minZ) * u
        sway = math.sin(u * math.pi)
        x = bend_x * sway + rng.uniform(-3.0, 3.0) * u
        y = bend_y * sway + rng.uniform(-3.0, 3.0) * u
        r = trunk_r * ((1.0 - 0.78 * u) ** 0.85)
        t_pts.append((x, y, z))
        t_rads.append(max(4.0, r))
    mb.add_tube(t_pts, t_rads, segs=8, slot_name=bark_slot, flare_root=True)

    # Helper to sample trunk position at fraction u
    def sample_trunk(u):
        idx = min(trunk_steps - 1, int(u * trunk_steps))
        local = (u * trunk_steps) - idx
        p0, p1 = t_pts[idx], t_pts[idx + 1]
        r0, r1 = t_rads[idx], t_rads[idx + 1]
        pos = (p0[0]+(p1[0]-p0[0])*local, p0[1]+(p1[1]-p0[1])*local, p0[2]+(p1[2]-p0[2])*local)
        return pos, r0 + (r1 - r0) * local

    # 2. Primary Limbs + Secondary Branches + Foliage Clusters
    leaf_tips = []
    for i in range(num_limbs):
        u_h = crown_start_frac + (0.98 - crown_start_frac) * ((i + 0.3) / num_limbs)
        u_h = min(0.98, max(crown_start_frac, u_h + rng.uniform(-0.04, 0.04)))
        base_p, base_r = sample_trunk(u_h / spec.get("trunk_top", 0.76) if u_h < spec.get("trunk_top", 0.76) else 0.98)
        yaw = i * 2.3999632 + rng.uniform(-0.35, 0.35)
        pitch = rng.uniform(limb_pitch_min, limb_pitch_max)
        # Higher limbs are shorter for natural dome/conical silhouette
        height_factor = 1.0 - 0.45 * ((u_h - crown_start_frac) / max(0.1, 1.0 - crown_start_frac))
        limb_len = R_crown * rng.uniform(0.68, 1.05) * height_factor
        d_dir = (math.cos(yaw)*math.cos(pitch), math.sin(yaw)*math.cos(pitch), math.sin(pitch))

        l_pts, l_rads = make_branch_curve(
            base_p, d_dir, limb_len,
            r_start=min(base_r * 0.65, trunk_r * 0.55),
            r_end=max(2.5, trunk_r * 0.14),
            steps=5, rng=rng, droop=droop * 0.5, curve_up=spec.get("curve_up", 0.12)
        )
        mb.add_tube(l_pts, l_rads, segs=6, slot_name=bark_slot)
        leaf_tips.append((l_pts[-1], 1.0))

        # Secondary branches
        for s in range(sub_per_limb):
            attach_idx = rng.randint(2, len(l_pts) - 1)
            sp = l_pts[attach_idx]
            sr = l_rads[attach_idx]
            syaw = yaw + rng.uniform(-1.1, 1.1)
            spitch = pitch + rng.uniform(-0.35, 0.45) - droop * 0.4
            slen = limb_len * rng.uniform(0.38, 0.65)
            sdir = (math.cos(syaw)*math.cos(spitch), math.sin(syaw)*math.cos(spitch), math.sin(spitch))
            s_pts, s_rads = make_branch_curve(
                sp, sdir, slen,
                r_start=sr * 0.65, r_end=max(1.5, sr * 0.22),
                steps=3, rng=rng, droop=droop * 0.9, curve_up=0.08
            )
            mb.add_tube(s_pts, s_rads, segs=4, slot_name=twig_slot)
            leaf_tips.append((s_pts[-1], 0.95))
            leaf_tips.append((s_pts[2], 0.75))

    # Crown apex leader branches
    apex_base = t_pts[-1]
    for k in range(3):
        ayaw = k * 2.094 + rng.uniform(-0.4, 0.4)
        apitch = rng.uniform(0.75, 1.25)
        alen = max(80.0, (H - trunk_top) * rng.uniform(0.75, 1.05))
        adir = (math.cos(ayaw)*math.cos(apitch), math.sin(ayaw)*math.cos(apitch), math.sin(apitch))
        a_pts, a_rads = make_branch_curve(apex_base, adir, alen, t_rads[-1]*0.7, 2.0, steps=4, rng=rng, droop=droop*0.3, curve_up=0.15)
        mb.add_tube(a_pts, a_rads, segs=5, slot_name=twig_slot)
        leaf_tips.append((a_pts[-1], 1.0))
        leaf_tips.append((a_pts[2], 0.85))

    # 3. Populate organic layered 3D leaf clusters around every tip
    for tip_pos, scale_f in leaf_tips:
        for c in range(clusters_per_tip):
            ox = rng.uniform(-1.0, 1.0) * cluster_r * 0.75
            oy = rng.uniform(-1.0, 1.0) * cluster_r * 0.75
            oz = rng.uniform(-0.6, 0.8) * cluster_r * 0.65
            cpos = (tip_pos[0]+ox, tip_pos[1]+oy, min(H - 10.0, tip_pos[2]+oz))
            # Outer/upper clusters get sunlit lighter leaf material
            is_sunlit = (cpos[2] > canopy_center[2] - 0.1 * H) and (rng.random() < 0.45)
            slot = leaf_light if is_sunlit else leaf_dark
            mb.add_leaf_cluster(
                cpos,
                radius=cluster_r * scale_f * rng.uniform(0.78, 1.22),
                canopy_center=canopy_center,
                rng=rng,
                slot_name=slot,
                droop=droop,
                flat_ratio=spec.get("flat_ratio", 0.72),
                num_fronds=spec.get("fronds", 3)
            )

    return mb


def build_conifer_fichte(name, seed):
    info = SOMMER_INFO[name]
    slot_names = [m["slot_name"] for m in info["materials"]]
    mb = MeshBuilder(slot_names)
    rng = random.Random(seed)
    H = info["max"][2]
    minZ = info["min"][2]
    R_max = 0.5 * (info["size"][0] + info["size"][1]) * 0.48
    bark_slot, leaf_slot = slot_names[0], slot_names[1]
    canopy_center = (0.0, 0.0, H * 0.52)

    # Straight tall tapered spruce trunk
    steps = 10
    t_pts, t_rads = [], []
    for i in range(steps + 1):
        u = i / steps
        z = minZ + (H * 0.96 - minZ) * u
        t_pts.append((rng.uniform(-4, 4)*u, rng.uniform(-4, 4)*u, z))
        t_rads.append(max(2.5, 28.0 * (1.0 - 0.92 * u)))
    mb.add_tube(t_pts, t_rads, segs=8, slot_name=bark_slot, flare_root=True)

    # 11 tiered branch whorls from 18% to 95% height
    num_tiers = 11
    for tier in range(num_tiers):
        u = 0.18 + 0.77 * (tier / (num_tiers - 1))
        z = H * u
        tier_r = R_max * (1.0 - 0.85 * ((u - 0.18) / 0.77))
        n_br = 6 if tier < 7 else 4
        for b in range(n_br):
            yaw = (2.0 * math.pi * b / n_br) + tier * 0.55 + rng.uniform(-0.2, 0.2)
            pitch = -0.18 + 0.25 * u + rng.uniform(-0.08, 0.08)
            blen = tier_r * rng.uniform(0.85, 1.12)
            bdir = (math.cos(yaw)*math.cos(pitch), math.sin(yaw)*math.cos(pitch), math.sin(pitch))
            b_pts, b_rads = make_branch_curve((0, 0, z), bdir, blen, max(3.0, 10.0*(1.0-u)), 1.5, steps=3, rng=rng, droop=0.15, curve_up=0.05)
            mb.add_tube(b_pts, b_rads, segs=4, slot_name=bark_slot)
            # Layered needle boughs along branch
            for bi in (1, 2, 3):
                p = b_pts[bi]
                cr = max(35.0, tier_r * 0.34 * (1.0 - 0.15 * bi))
                mb.add_leaf_cluster(p, cr, canopy_center, rng, leaf_slot, droop=0.18, flat_ratio=0.58, num_fronds=3)
    # Spire tip cluster
    mb.add_leaf_cluster((0, 0, H * 0.96), 55.0, canopy_center, rng, leaf_slot, droop=0.0, flat_ratio=0.5, num_fronds=4)
    return mb


def build_shrub(name, seed):
    info = SOMMER_INFO[name]
    slot_names = [m["slot_name"] for m in info["materials"]]
    mb = MeshBuilder(slot_names)
    rng = random.Random(seed)
    H = info["max"][2]
    minZ = info["min"][2]
    R = 0.5 * (info["size"][0] + info["size"][1]) * 0.45
    bark_slot, leaf_light, leaf_dark = slot_names[0], slot_names[1], slot_names[2]
    canopy_center = (0.0, 0.0, H * 0.45)

    # 9 radiating woody stems from base
    for i in range(9):
        yaw = i * 2.3999632 + rng.uniform(-0.3, 0.3)
        pitch = rng.uniform(0.35, 1.05)
        slen = H * rng.uniform(0.75, 1.08)
        sdir = (math.cos(yaw)*math.cos(pitch), math.sin(yaw)*math.cos(pitch), math.sin(pitch))
        base = (rng.uniform(-18, 18), rng.uniform(-18, 18), minZ)
        s_pts, s_rads = make_branch_curve(base, sdir, slen, 8.5, 2.0, steps=4, rng=rng, droop=0.12, curve_up=0.05)
        mb.add_tube(s_pts, s_rads, segs=5, slot_name=bark_slot)
        for pi in (2, 3, 4):
            for _ in range(3):
                p = add(s_pts[pi], (rng.uniform(-35, 35), rng.uniform(-35, 35), rng.uniform(-20, 25)))
                slot = leaf_light if (p[2] > H * 0.48 and rng.random() < 0.55) else leaf_dark
                mb.add_leaf_cluster(p, rng.uniform(42, 68), canopy_center, rng, slot, droop=0.15, flat_ratio=0.78, num_fronds=3)
    return mb


SPECS = {
    "SM_Baum_Birke_Sommer": dict(trunk_r=22.0, crown_start=0.38, limbs=7, sub_limbs=3, cluster_r=78.0, clusters_per_tip=2, droop=0.35, limb_pitch=(0.35, 0.85), fronds=3),
    "SM_Baum_Jung_Klein_Sommer": dict(trunk_r=14.0, crown_start=0.36, limbs=6, sub_limbs=2, cluster_r=55.0, clusters_per_tip=3, droop=0.05, limb_pitch=(0.35, 0.90), fronds=3),
    "SM_Baum_Kastanie_Sommer": dict(trunk_r=38.0, crown_start=0.32, limbs=8, sub_limbs=3, cluster_r=135.0, clusters_per_tip=3, droop=0.10, limb_pitch=(0.20, 0.72), fronds=3),
    "SM_Baum_Kiefer_Sommer": dict(trunk_r=30.0, crown_start=0.58, limbs=7, sub_limbs=3, cluster_r=110.0, clusters_per_tip=2, droop=0.05, limb_pitch=(0.05, 0.45), flat_ratio=0.52, fronds=3, trunk_top=0.84),
    "SM_Baum_Laub_Gross_Sommer": dict(trunk_r=34.0, crown_start=0.34, limbs=7, sub_limbs=3, cluster_r=115.0, clusters_per_tip=3, droop=0.08, limb_pitch=(0.25, 0.78), fronds=3),
    "SM_Baum_Laub_Schlank_Sommer": dict(trunk_r=24.0, crown_start=0.35, limbs=7, sub_limbs=3, cluster_r=76.0, clusters_per_tip=3, droop=0.05, limb_pitch=(0.50, 1.05), fronds=3),
    "SM_Baum_Linde_Sommer": dict(trunk_r=32.0, crown_start=0.33, limbs=7, sub_limbs=3, cluster_r=112.0, clusters_per_tip=3, droop=0.12, limb_pitch=(0.25, 0.75), fronds=3),
    "SM_Baum_Obstbaum_Sommer": dict(trunk_r=16.0, crown_start=0.35, limbs=6, sub_limbs=3, cluster_r=64.0, clusters_per_tip=2, droop=0.10, limb_pitch=(0.20, 0.70), fronds=3),
    "SM_Baum_Pappel_Sommer": dict(trunk_r=26.0, crown_start=0.22, limbs=10, sub_limbs=2, cluster_r=82.0, clusters_per_tip=2, droop=0.0, limb_pitch=(0.95, 1.32), fronds=3, trunk_top=0.88),
    "SM_Baum_Weide_Sommer": dict(trunk_r=34.0, crown_start=0.30, limbs=7, sub_limbs=3, cluster_r=115.0, clusters_per_tip=3, droop=0.78, limb_pitch=(0.20, 0.65), flat_ratio=0.60, fronds=3, curve_up=-0.05),
}

seed_base = 1000
for idx, name in enumerate(sorted(SOMMER_INFO.keys())):
    seed = seed_base + idx * 37
    if name == "SM_Baum_Nadel_Fichte_Sommer":
        mb = build_conifer_fichte(name, seed)
    elif name == "SM_Gebuesch_Niedrig_Sommer":
        mb = build_shrub(name, seed)
    else:
        mb = build_deciduous_tree(name, seed, SPECS[name])
    out_path = os.path.join(OUT_DIR, f"{name}.obj")
    nv, nt = mb.write_obj(out_path, name)
    old_t = SOMMER_INFO[name]["tris"]
    print(f"Generated {name}: {old_t} -> {nt} tris ({nv} verts, slots={mb.slot_names})")

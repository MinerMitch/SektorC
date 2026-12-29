import math, random, os

OUT_DIR = r"D:\SektorC\Assets\PCG_Foliage"
os.makedirs(OUT_DIR, exist_ok=True)

def write_obj(path, verts, uvs, norms, faces, mat_name="M_Grass"):
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# Generated for SektorC PCG\n")
        f.write(f"o {os.path.splitext(os.path.basename(path))[0]}\n")
        f.write(f"usemtl {mat_name}\n")
        for x, y, z in verts:
            f.write(f"v {x:.4f} {y:.4f} {z:.4f}\n")
        for u, v in uvs:
            f.write(f"vt {u:.4f} {v:.4f}\n")
        for nx, ny, nz in norms:
            f.write(f"vn {nx:.4f} {ny:.4f} {nz:.4f}\n")
        for a, b, c in faces:
            f.write(f"f {a}/{a}/{a} {b}/{b}/{b} {c}/{c}/{c}\n")
    print(f"Wrote {os.path.basename(path)}: {len(verts)} verts, {len(faces)} tris")

def normalize(v):
    l = math.sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2])
    if l < 1e-8:
        return (0.0, 0.0, 1.0)
    return (v[0]/l, v[1]/l, v[2]/l)

def make_grass_clump(filename, seed, num_blades, radius_cm, h_min, h_max, w_base, segs=4, droop_min=0.35, droop_max=0.95, leaf_profile=False):
    rng = random.Random(seed)
    verts, uvs, norms, faces = [], [], [], []
    # Note: OBJ Y-up vs UE Z-up -> UE OBJ import defaults to Z-up if axis converted or we write in UE cm (X, Y, Z)
    # Let's check: UE static mesh import from OBJ swaps Y/Z by default (standard OBJ is Y-up).
    # So in OBJ we write (x, z_height, -y) so UE imports with +Z up!
    # Wait: let's verify standard UE OBJ importer: OBJ (X, Y_up, Z) -> UE (X, -Z, Y_up) -> Z is height!
    # Writing (x, height, y) in OBJ gives Z = height in UE!
    for i in range(num_blades):
        # Golden angle + jitter distribution inside disc
        r = radius_cm * math.sqrt((i + 0.5) / num_blades) * rng.uniform(0.65, 1.05)
        ang = i * 2.3999632 + rng.uniform(-0.35, 0.35)
        bx = r * math.cos(ang)
        by = r * math.sin(ang)

        # Blade facing direction (mostly outward from clump center + randomness)
        yaw = ang + rng.uniform(-0.9, 0.9)
        dir_x = math.cos(yaw)
        dir_y = math.sin(yaw)
        # Side vector perpendicular to bend direction
        side_x = -dir_y
        side_y = dir_x

        h = rng.uniform(h_min, h_max)
        w0 = w_base * rng.uniform(0.75, 1.35)
        droop = rng.uniform(droop_min, droop_max)
        lean = rng.uniform(0.15, 0.55) * h

        base_idx = len(verts) + 1
        for s in range(segs + 1):
            t = s / segs
            # Horizontal reach curves outward quadratically
            reach = lean * (t ** 1.65)
            # Height rises then droops slightly near tip
            z = h * (t - 0.28 * droop * (t ** 2.5))
            if leaf_profile:
                # Wider in middle, pointed at tip & narrowed at base
                w = w0 * math.sin(math.pi * (0.12 + 0.88 * t))
                if s == segs:
                    w = 0.0
            else:
                # Tapered grass blade
                w = w0 * (1.0 - (t ** 1.35))

            cx = bx + dir_x * reach
            cy = by + dir_y * reach

            # Upward-biased smooth normal for soft Lumen grass shading
            nx = dir_x * (0.35 * t)
            ny = dir_y * (0.35 * t)
            nz = 1.0
            nrm = normalize((nx, ny, nz))

            if s < segs:
                # Left & right vertices
                lx, ly = cx - side_x * w * 0.5, cy - side_y * w * 0.5
                rx, ry = cx + side_x * w * 0.5, cy + side_y * w * 0.5
                # Slight V-fold along blade center? Keep 2 verts per row for clean lean triangles
                verts.append((lx, ly, z))
                uvs.append((0.0, t))
                norms.append(nrm)

                verts.append((rx, ry, z))
                uvs.append((1.0, t))
                norms.append(nrm)
            else:
                # Tip single vertex
                verts.append((cx, cy, z))
                uvs.append((0.5, 1.0))
                norms.append(nrm)

        # Build triangles for blade
        for s in range(segs - 1):
            i0 = base_idx + s * 2
            i1 = i0 + 1
            i2 = i0 + 2
            i3 = i0 + 3
            faces.append((i0, i1, i3))
            faces.append((i0, i3, i2))
        # Tip triangle
        t0 = base_idx + (segs - 1) * 2
        t1 = t0 + 1
        tip = t0 + 2
        faces.append((t0, t1, tip))

    write_obj(os.path.join(OUT_DIR, filename), verts, uvs, norms, faces, "M_PCG_Grass")

def make_pebble_group(filename, seed=404):
    rng = random.Random(seed)
    verts, uvs, norms, faces = [], [], [], []
    # 4 irregular stones clustered in ~35cm diameter
    stone_specs = [
        (0.0, 0.0, 11.0, 8.5, 5.5),
        (14.0, 7.0, 8.0, 6.5, 4.2),
        (-11.0, 9.0, 7.5, 6.0, 3.8),
        (5.0, -13.0, 6.5, 5.5, 3.5),
    ]
    rings = 6
    sectors = 10
    for cx, cy, rx, ry, rz in stone_specs:
        yaw = rng.uniform(0, 6.28)
        ca, sa = math.cos(yaw), math.sin(yaw)
        # Random harmonic perturbation per stone
        p1, p2, p3 = rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28)
        base_idx = len(verts) + 1
        for r in range(rings + 1):
            phi = math.pi * r / rings  # 0 (top) to pi (bottom)
            sp = math.sin(phi)
            cp = math.cos(phi)
            for s in range(sectors + 1):
                theta = 2.0 * math.pi * s / sectors
                ct = math.cos(theta)
                st = math.sin(theta)
                # Organic displacement
                disp = 1.0 + 0.14 * math.sin(3*theta + p1) * sp + 0.10 * math.cos(2*phi + p2) + 0.08 * math.sin(5*theta - 2*phi + p3)
                lx = rx * sp * ct * disp
                ly = ry * sp * st * disp
                lz = rz * cp * disp
                # Flatten bottom slightly so stone sits grounded
                if lz < -rz * 0.25:
                    lz = -rz * 0.25 + (lz + rz * 0.25) * 0.2
                # Rotate by yaw and translate
                wx = cx + lx * ca - ly * sa
                wy = cy + lx * sa + ly * ca
                wz = lz + rz * 0.35
                nrm = normalize((sp * ct, sp * st, cp))
                verts.append((wx, wy, wz))
                uvs.append((s / sectors, r / rings))
                norms.append(nrm)
        for r in range(rings):
            for s in range(sectors):
                i0 = base_idx + r * (sectors + 1) + s
                i1 = i0 + 1
                i2 = i0 + (sectors + 1)
                i3 = i2 + 1
                faces.append((i0, i2, i1))
                faces.append((i1, i2, i3))
    write_obj(os.path.join(OUT_DIR, filename), verts, uvs, norms, faces, "M_PCG_Kiesel")

make_grass_clump("SM_PCG_Gras_Lang.obj", 101, num_blades=36, radius_cm=30.0, h_min=35.0, h_max=55.0, w_base=3.2, segs=4, droop_min=0.4, droop_max=0.95, leaf_profile=False)
make_grass_clump("SM_PCG_Gras_Kurz.obj", 202, num_blades=28, radius_cm=24.0, h_min=18.0, h_max=30.0, w_base=2.6, segs=3, droop_min=0.25, droop_max=0.65, leaf_profile=False)
make_grass_clump("SM_PCG_Wildkraut.obj", 303, num_blades=42, radius_cm=32.0, h_min=22.0, h_max=42.0, w_base=7.5, segs=4, droop_min=0.55, droop_max=1.15, leaf_profile=True)
make_pebble_group("SM_PCG_Kiesel_Gruppe.obj", 404)


import json, math, os

data = json.load(open("D:/SektorC/Scripts/ge132/osm_terrain_z.json"))
out_dir = "D:/SektorC/Scripts/ge132/meshes"
os.makedirs(out_dir, exist_ok=True)

KX, KY = -504719.0, -104756.0   # Autobahnkreuz Chemnitz (A4 x A72)
MX, MY = -319791.0, -189521.0   # AS Chemnitz-Mitte (A4 x Leipziger Str)

# Build a fast spatial lookup of valid terrain Z values for fallback
valid_z = []
for k in ("A4", "A72", "motorway_link", "Leipziger"):
    for w in data[k]:
        for x, y, z in w["pts_z"]:
            if z is not None:
                valid_z.append((x, y, z))

def nearest_z(x, y):
    best_d = 1e18
    best_z = 2250.0
    for vx, vy, vz in valid_z:
        d = (vx - x)**2 + (vy - y)**2
        if d < best_d:
            best_d = d
            best_z = vz
    return best_z

def fill_and_smooth_z(pts_z, passes=6):
    pts = []
    for x, y, z in pts_z:
        if z is None:
            z = nearest_z(x, y)
        pts.append([x, y, z])
    if len(pts) < 3:
        return pts
    raw_z = [p[2] for p in pts]
    for _ in range(passes):
        nz = [pts[0][2]]
        for i in range(1, len(pts) - 1):
            nz.append(0.25 * pts[i-1][2] + 0.5 * pts[i][2] + 0.25 * pts[i+1][2])
        nz.append(pts[-1][2])
        for i in range(len(pts)):
            pts[i][2] = max(nz[i], raw_z[i] + 25.0)
    return pts

def cosine_bell(d, R):
    if d >= R:
        return 0.0
    return 0.5 * (1.0 + math.cos(math.pi * d / R))

# Compute A4 base surface Z along A4 ways (ground level: terrain + 45cm)
a4_ref_pts = []
for w in data["A4"]:
    sp = fill_and_smooth_z(w["pts_z"], 8)
    for x, y, z in sp:
        # Smooth blend west end (X=-530k..-548k) to SM_A4_West_Road Z=2246.1
        z_road = z + 65.0
        if x < -530000:
            t = max(0.0, min(1.0, (-530000.0 - x) / 18000.0))
            z_road = z_road * (1.0 - t) + 2246.1 * t
        a4_ref_pts.append((x, y, z_road))

def a4_z_at(x, y):
    best_d = 1e18
    best_z = 2300.0
    for ax, ay, az in a4_ref_pts:
        d = (ax - x)**2 + (ay - y)**2
        if d < best_d:
            best_d = d
            best_z = az
    return best_z, math.sqrt(best_d)

def a72_bridge_dz(x, y):
    # Distance to A4 centerline near Kreuz
    _, d_a4 = a4_z_at(x, y)
    d_k = math.hypot(x - KX, y - KY)
    if d_k > 32000.0:
        return 0.0
    # Cosine bell over 220m from A4 centerline
    return 680.0 * cosine_bell(d_a4, 22000.0)

def mitte_bridge_dz(x, y):
    _, d_a4 = a4_z_at(x, y)
    d_m = math.hypot(x - MX, y - MY)
    if d_m > 26000.0:
        return 0.0
    return 680.0 * cosine_bell(d_a4, 18000.0)

# OBJ Builder with strict UE -> OBJ axis conversion: (ux, uy, uz) -> v ux (-uy) uz
# And guaranteed outward/upward winding!
class ObjBuilder:
    def __init__(self):
        self.verts = []
        self.uvs = []
        self.faces = {}  # mat_name -> list of ((v0,vt0),(v1,vt1),(v2,vt2))

    def add_v(self, ux, uy, uz):
        # UE (ux, uy, uz) -> OBJ (ux, -uy, uz)
        self.verts.append((ux, -uy, uz))
        return len(self.verts)

    def add_uv(self, u, v):
        self.uvs.append((u, v))
        return len(self.uvs)

    def add_tri(self, mat, a, b, c, uva, uvb, uvc):
        self.faces.setdefault(mat, []).append(((a, uva), (b, uvb), (c, uvc)))

    def add_quad_up(self, mat, p00, p10, p11, p01, uv00, uv10, uv11, uv01):
        # Ensure normal points +Z in OBJ space (which is +Z in UE!)
        v0 = self.verts[p00 - 1]
        v1 = self.verts[p10 - 1]
        v2 = self.verts[p11 - 1]
        # cross (v1-v0) x (v2-v0)
        cx = (v1[1]-v0[1])*(v2[2]-v0[2]) - (v1[2]-v0[2])*(v2[1]-v0[1])
        cy = (v1[2]-v0[2])*(v2[0]-v0[0]) - (v1[0]-v0[0])*(v2[2]-v0[2])
        cz = (v1[0]-v0[0])*(v2[1]-v0[1]) - (v1[1]-v0[1])*(v2[0]-v0[0])
        if cz >= 0:
            self.add_tri(mat, p00, p10, p11, uv00, uv10, uv11)
            self.add_tri(mat, p00, p11, p01, uv00, uv11, uv01)
        else:
            self.add_tri(mat, p00, p11, p10, uv00, uv11, uv10)
            self.add_tri(mat, p00, p01, p11, uv00, uv01, uv11)

    def add_quad_down(self, mat, p00, p10, p11, p01, uv00, uv10, uv11, uv01):
        v0 = self.verts[p00 - 1]
        v1 = self.verts[p10 - 1]
        v2 = self.verts[p11 - 1]
        cz = (v1[0]-v0[0])*(v2[1]-v0[1]) - (v1[1]-v0[1])*(v2[0]-v0[0])
        if cz <= 0:
            self.add_tri(mat, p00, p10, p11, uv00, uv10, uv11)
            self.add_tri(mat, p00, p11, p01, uv00, uv11, uv01)
        else:
            self.add_tri(mat, p00, p11, p10, uv00, uv11, uv10)
            self.add_tri(mat, p00, p01, p11, uv00, uv01, uv11)

    def add_quad_raw(self, mat, p00, p10, p11, p01, uv00, uv10, uv11, uv01):
        self.add_tri(mat, p00, p10, p11, uv00, uv10, uv11)
        self.add_tri(mat, p00, p11, p01, uv00, uv11, uv01)

    def write(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write("# GE132 OSM-Exact Road Mesh\n")
            for x, y, z in self.verts:
                f.write(f"v {x:.2f} {y:.2f} {z:.2f}\n")
            for u, v in self.uvs:
                f.write(f"vt {u:.5f} {v:.5f}\n")
            for mat, tris in self.faces.items():
                if not tris: continue
                f.write(f"usemtl {mat}\n")
                for (a, ua), (b, ub), (c, uc) in tris:
                    f.write(f"f {a}/{ua} {b}/{ub} {c}/{uc}\n")
        total_tris = sum(len(t) for t in self.faces.values())
        print(f"WROTE {os.path.basename(path)}: {len(self.verts)} verts, {total_tris} tris, mats={list(self.faces.keys())}")

def add_road_ribbon(
    ob, pts, half_w, asphalt_mat,
    uv_mode="a72",          # "a72" (2000cm tile) or "b95_full" (u=0..1) or "b95_half" (u=0..0.5)
    add_markings=True,
    marking_mat="M_A72_Markierung_Weiss",
    add_guardrails=True,
    guardrail_mat="M_A72_Guardrail_PBR",
    bridge_mask=None,       # list of bool per point
    concrete_mat="M_Bridge_Concrete_PBR",
    add_curbs=False,
    curb_mat="M_GE117_Granite_Curb",
    sidewalk_mat="M_B95_Sidewalk_GE116",
    z_bias=0.0,
    skirt_drop=220.0,
    skirt_out=260.0,
    add_ground_guardrails=False,
    add_center_marking=False,
    skirt_left=True,
    skirt_right=True,
    guardrail_left=True,
    guardrail_right=True,
):
    n = len(pts)
    if n < 2:
        return
    if bridge_mask is None:
        bridge_mask = [False] * n

    # Compute tangents, right-normals (in UE XY), and cumulative length s
    rights = []
    s_vals = [0.0]
    for i in range(n):
        if i > 0:
            s_vals.append(s_vals[-1] + math.hypot(pts[i][0]-pts[i-1][0], pts[i][1]-pts[i-1][1]))
        j0 = max(0, i - 1)
        j1 = min(n - 1, i + 1)
        dx = pts[j1][0] - pts[j0][0]
        dy = pts[j1][1] - pts[j0][1]
        L = math.hypot(dx, dy) or 1.0
        tx, ty = dx / L, dy / L
        # Right vector in UE XY (clockwise from tangent in top-down where +X=E, +Y=S): (-ty, tx)
        rights.append((-ty, tx))

    # Build top asphalt strip
    L_ids, R_ids = [], []
    uvL_ids, uvR_ids = [], []
    for i, (x, y, z) in enumerate(pts):
        rx, ry = rights[i]
        zz = z + z_bias
        L_ids.append(ob.add_v(x - rx * half_w, y - ry * half_w, zz))
        R_ids.append(ob.add_v(x + rx * half_w, y + ry * half_w, zz))
        if uv_mode == "a72":
            u0, u1 = -half_w / 2000.0, half_w / 2000.0
            v = s_vals[i] / 2000.0
        elif uv_mode == "b95_full":
            u0, u1 = 0.0, 1.0
            v = s_vals[i] / 1555.0
        else:  # b95_half
            u0, u1 = 0.0, 0.5
            v = s_vals[i] / 1555.0
        uvL_ids.append(ob.add_uv(u0, v))
        uvR_ids.append(ob.add_uv(u1, v))

    for i in range(n - 1):
        ob.add_quad_up(asphalt_mat, L_ids[i], R_ids[i], R_ids[i+1], L_ids[i+1],
                       uvL_ids[i], uvR_ids[i], uvR_ids[i+1], uvL_ids[i+1])

    # White edge markings (+1.5cm above asphalt) for A4/A72/ramps
    if add_markings:
        mw = 18.0  # 18 cm white line
        for side in (-1.0, 1.0):
            off_in = side * (half_w - 55.0)
            off_out = side * (half_w - 55.0 + mw)
            if off_in > off_out:
                off_in, off_out = off_out, off_in
            m0s, m1s, u0s, u1s = [], [], [], []
            for i, (x, y, z) in enumerate(pts):
                rx, ry = rights[i]
                zz = z + z_bias + 1.8
                m0s.append(ob.add_v(x + rx * off_in, y + ry * off_in, zz))
                m1s.append(ob.add_v(x + rx * off_out, y + ry * off_out, zz))
                u0s.append(ob.add_uv(0.0, s_vals[i] / 500.0))
                u1s.append(ob.add_uv(1.0, s_vals[i] / 500.0))
            for i in range(n - 1):
                ob.add_quad_up(marking_mat, m0s[i], m1s[i], m1s[i+1], m0s[i+1],
                               u0s[i], u1s[i], u1s[i+1], u0s[i+1])
        if add_center_marking:
            mw = 16.0
            m0s, m1s, u0s, u1s = [], [], [], []
            for i, (x, y, z) in enumerate(pts):
                rx, ry = rights[i]
                zz = z + z_bias + 1.8
                m0s.append(ob.add_v(x - rx * mw * 0.5, y - ry * mw * 0.5, zz))
                m1s.append(ob.add_v(x + rx * mw * 0.5, y + ry * mw * 0.5, zz))
                u0s.append(ob.add_uv(0.0, s_vals[i] / 500.0))
                u1s.append(ob.add_uv(1.0, s_vals[i] / 500.0))
            for i in range(n - 1):
                ob.add_quad_up(marking_mat, m0s[i], m1s[i], m1s[i+1], m0s[i+1],
                               u0s[i], u1s[i], u1s[i+1], u0s[i+1])

    # Side embankments (ground) OR concrete bridge deck underside & sides (bridge)
    deck_thick = 85.0
    for i in range(n - 1):
        is_br = bridge_mask[i] or bridge_mask[i+1]
        x0, y0, z0 = pts[i]; z0 += z_bias
        x1, y1, z1 = pts[i+1]; z1 += z_bias
        rx0, ry0 = rights[i]; rx1, ry1 = rights[i+1]
        v0_uv = ob.add_uv(0.0, s_vals[i] / 500.0)
        v1_uv = ob.add_uv(1.0, s_vals[i] / 500.0)
        v2_uv = ob.add_uv(1.0, s_vals[i+1] / 500.0)
        v3_uv = ob.add_uv(0.0, s_vals[i+1] / 500.0)
        if is_br:
            # Concrete bridge box underside & side beams
            bw = half_w + 40.0
            bl0 = ob.add_v(x0 - rx0*bw, y0 - ry0*bw, z0 - deck_thick)
            br0 = ob.add_v(x0 + rx0*bw, y0 + ry0*bw, z0 - deck_thick)
            bl1 = ob.add_v(x1 - rx1*bw, y1 - ry1*bw, z1 - deck_thick)
            br1 = ob.add_v(x1 + rx1*bw, y1 + ry1*bw, z1 - deck_thick)
            tl0 = ob.add_v(x0 - rx0*bw, y0 - ry0*bw, z0)
            tr0 = ob.add_v(x0 + rx0*bw, y0 + ry0*bw, z0)
            tl1 = ob.add_v(x1 - rx1*bw, y1 - ry1*bw, z1)
            tr1 = ob.add_v(x1 + rx1*bw, y1 + ry1*bw, z1)
            # Bottom face (-Z normal)
            ob.add_quad_down(concrete_mat, bl0, br0, br1, bl1, v0_uv, v1_uv, v2_uv, v3_uv)
            # Side faces (outward)
            ob.add_quad_raw(concrete_mat, tl0, tl1, bl1, bl0, v0_uv, v3_uv, v2_uv, v1_uv)
            ob.add_quad_raw(concrete_mat, tr0, br0, br1, tr1, v0_uv, v1_uv, v2_uv, v3_uv)
            # Top concrete parapet edges (40cm wide)
            ob.add_quad_up(concrete_mat, tl0, L_ids[i], L_ids[i+1], tl1, v0_uv, v1_uv, v2_uv, v3_uv)
            ob.add_quad_up(concrete_mat, R_ids[i], tr0, tr1, R_ids[i+1], v0_uv, v1_uv, v2_uv, v3_uv)
        else:
            # Ground embankment skirts (sloping down into terrain so zero floating edges!)
            el0 = ob.add_v(x0 - rx0*(half_w+skirt_out), y0 - ry0*(half_w+skirt_out), z0 - skirt_drop)
            el1 = ob.add_v(x1 - rx1*(half_w+skirt_out), y1 - ry1*(half_w+skirt_out), z1 - skirt_drop)
            er0 = ob.add_v(x0 + rx0*(half_w+skirt_out), y0 + ry0*(half_w+skirt_out), z0 - skirt_drop)
            er1 = ob.add_v(x1 + rx1*(half_w+skirt_out), y1 + ry1*(half_w+skirt_out), z1 - skirt_drop)
            if skirt_left:
                ob.add_quad_up(concrete_mat if add_curbs else asphalt_mat, el0, L_ids[i], L_ids[i+1], el1, v0_uv, v1_uv, v2_uv, v3_uv)
            if skirt_right:
                ob.add_quad_up(concrete_mat if add_curbs else asphalt_mat, R_ids[i], er0, er1, R_ids[i+1], v0_uv, v1_uv, v2_uv, v3_uv)

    # Outer guardrails: bridge edges always; optional ground-edge rails for open Autobahn bows.
    if add_guardrails or add_ground_guardrails:
        gw = 20.0
        gh = 85.0
        for side in (-1.0, 1.0):
            if side < 0 and not guardrail_left:
                continue
            if side > 0 and not guardrail_right:
                continue
            off = side * (half_w + 35.0)
            for i in range(n - 1):
                on_bridge = bridge_mask[i] or bridge_mask[i+1]
                if add_guardrails and on_bridge:
                    pass
                elif add_ground_guardrails and not on_bridge:
                    pass
                else:
                    continue
                x0, y0, z0 = pts[i]; z0 += z_bias
                x1, y1, z1 = pts[i+1]; z1 += z_bias
                rx0, ry0 = rights[i]; rx1, ry1 = rights[i+1]
                # Top & inner/outer faces of guardrail
                ti0 = ob.add_v(x0 + rx0*(off - side*gw*0.5), y0 + ry0*(off - side*gw*0.5), z0 + gh)
                to0 = ob.add_v(x0 + rx0*(off + side*gw*0.5), y0 + ry0*(off + side*gw*0.5), z0 + gh)
                ti1 = ob.add_v(x1 + rx1*(off - side*gw*0.5), y1 + ry1*(off - side*gw*0.5), z1 + gh)
                to1 = ob.add_v(x1 + rx1*(off + side*gw*0.5), y1 + ry1*(off + side*gw*0.5), z1 + gh)
                bi0 = ob.add_v(x0 + rx0*(off - side*gw*0.5), y0 + ry0*(off - side*gw*0.5), z0 + 25.0)
                bo0 = ob.add_v(x0 + rx0*(off + side*gw*0.5), y0 + ry0*(off + side*gw*0.5), z0 + 25.0)
                bi1 = ob.add_v(x1 + rx1*(off - side*gw*0.5), y1 + ry1*(off - side*gw*0.5), z1 + 25.0)
                bo1 = ob.add_v(x1 + rx1*(off + side*gw*0.5), y1 + ry1*(off + side*gw*0.5), z1 + 25.0)
                u0 = ob.add_uv(0.0, s_vals[i] / 400.0)
                u1 = ob.add_uv(1.0, s_vals[i] / 400.0)
                u2 = ob.add_uv(1.0, s_vals[i+1] / 400.0)
                u3 = ob.add_uv(0.0, s_vals[i+1] / 400.0)
                ob.add_quad_up(guardrail_mat, ti0, to0, to1, ti1, u0, u1, u2, u3)
                # Inner face (facing road) & outer face
                if side > 0:
                    ob.add_quad_raw(guardrail_mat, ti0, ti1, bi1, bi0, u0, u3, u2, u1)
                    ob.add_quad_raw(guardrail_mat, to0, bo0, bo1, to1, u0, u1, u2, u3)
                else:
                    ob.add_quad_raw(guardrail_mat, ti0, bi0, bi1, ti1, u0, u1, u2, u3)
                    ob.add_quad_raw(guardrail_mat, to0, to1, bo1, bo0, u0, u3, u2, u1)

def lerp_table(table, key):
    if key <= table[0][0]:
        return table[0][1]
    if key >= table[-1][0]:
        return table[-1][1]
    for i in range(len(table) - 1):
        x0, v0 = table[i]
        x1, v1 = table[i + 1]
        if x0 <= key <= x1 or x1 <= key <= x0:
            t = 0.0 if x1 == x0 else (key - x0) / (x1 - x0)
            return v0 * (1.0 - t) + v1 * t
    return table[-1][1]

def catmull_rom(p0, p1, p2, p3, t):
    t2 = t * t
    t3 = t2 * t
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * t
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
    )

def sample_catmull(waypoints, samples_per_seg=16):
    pts = []
    n = len(waypoints)
    for i in range(n - 1):
        p0 = waypoints[max(0, i - 1)]
        p1 = waypoints[i]
        p2 = waypoints[i + 1]
        p3 = waypoints[min(n - 1, i + 2)]
        last = (i == n - 2)
        count = samples_per_seg if not last else samples_per_seg + 1
        for k in range(count):
            t = k / float(samples_per_seg)
            pts.append((
                catmull_rom(p0[0], p1[0], p2[0], p3[0], t),
                catmull_rom(p0[1], p1[1], p2[1], p3[1], t),
            ))
    # Dedup consecutive
    out = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 40.0:
            out.append(p)
    return out

def clip_polyline_pred(pts, pred):
    segs = []
    cur = []
    for i, p in enumerate(pts):
        inside = pred(p)
        if inside:
            if not cur and i > 0:
                cur.append(pts[i - 1])
            cur.append(p)
        else:
            if cur:
                cur.append(p)
                if len(cur) >= 2:
                    segs.append(cur)
                cur = []
    if len(cur) >= 2:
        segs.append(cur)
    return segs

def clip_polyline(pts, xmin, xmax, ymin, ymax):
    # Return contiguous sub-polylines inside bbox (with 1-segment overlap)
    segs = []
    cur = []
    for i, p in enumerate(pts):
        inside = (xmin <= p[0] <= xmax and ymin <= p[1] <= ymax)
        if inside:
            if not cur and i > 0:
                cur.append(pts[i-1])
            cur.append(p)
        else:
            if cur:
                cur.append(p)
                if len(cur) >= 2:
                    segs.append(cur)
                cur = []
    if len(cur) >= 2:
        segs.append(cur)
    return segs

# ==============================================================================
# 1. BUILD SM_KreuzChemnitz_OSM_GE132.obj
# ==============================================================================
ob_kreuz = ObjBuilder()

# Live SM_A4_West_Road carriageway centers (Y) and deck Z, sampled on L_Schlossberg
A4_WEST_SOUTH_Y = [(-558000.0, -98280.0), (-556000.0, -98920.0), (-554000.0, -99160.0),
                   (-550000.0, -99560.0), (-548000.0, -99880.0), (-546000.0, -100200.0),
                   (-544000.0, -100520.0), (-542000.0, -100800.0)]
A4_WEST_NORTH_Y = [(-558000.0, -96600.0), (-556000.0, -97000.0), (-554000.0, -97320.0),
                   (-552000.0, -97720.0), (-550000.0, -98040.0), (-548000.0, -98280.0),
                   (-546000.0, -98520.0), (-544000.0, -98840.0), (-542000.0, -99120.0)]
A4_WEST_Z = [(-558000.0, 2310.5), (-556000.0, 2302.2), (-554000.0, 2290.7),
             (-552000.0, 2279.8), (-550000.0, 2269.6), (-548000.0, 2261.3),
             (-546000.0, 2251.1), (-544000.0, 2241.2), (-542000.0, 2232.0)]
# Live SC_SM_A4_Complete_OSM_GE132 combined center Y/Z
A4_EAST_Y = [(-448000.0, -113900.0), (-445000.0, -113700.0), (-442000.0, -114400.0),
             (-438000.0, -115200.0), (-435000.0, -115700.0)]
A4_EAST_Z = [(-448000.0, 2253.0), (-445000.0, 2223.6), (-442000.0, 2206.2),
             (-438000.0, 2186.7), (-435000.0, 2172.1)]
# Live CRO_ChemnitzWest_Roads A72 south continuation Z
A72_SOUTH_Z = [(-45000.0, 2170.0), (-44000.0, 2170.0), (-43000.0, 2167.2),
               (-41000.0, 2169.7), (-39000.0, 2181.7), (-37000.0, 2175.8),
               (-35000.0, 2178.1), (-33000.0, 2180.5), (-29000.0, 2175.8),
               (-25000.0, 2186.1), (-21000.0, 2194.0), (-17000.0, 2202.8),
               (-13000.0, 2207.2), (-9000.0, 2215.0), (-5000.0, 2222.4)]

# 1a. A4 through Kreuz (X in [-548000..-438000], overlap east into A4 Complete)
for w in data["A4"]:
    sp = fill_and_smooth_z(w["pts_z"], 8)
    for seg in clip_polyline(sp, -558000, -438000, -155000, -50000):
        pts = []
        for x, y, z in seg:
            z_road = z + 65.0
            y_adj = y
            # Smooth west blend onto the matching SM_A4_West_Road carriageway + Z
            if x < -530000:
                t = max(0.0, min(1.0, (-530000.0 - x) / 18000.0))
                s_t = t * t * (3.0 - 2.0 * t)
                south_y = lerp_table(A4_WEST_SOUTH_Y, x)
                north_y = lerp_table(A4_WEST_NORTH_Y, x)
                y_tgt = south_y if abs(y - south_y) <= abs(y - north_y) else north_y
                z_tgt = lerp_table(A4_WEST_Z, x)
                y_adj = y * (1.0 - s_t) + y_tgt * s_t
                z_road = z_road * (1.0 - s_t) + z_tgt * s_t
            # Smooth east blend onto SC_SM_A4_Complete_OSM_GE132
            if x > -448000:
                t = max(0.0, min(1.0, (x - (-448000.0)) / 10000.0))
                s_t = t * t * (3.0 - 2.0 * t)
                z_tgt = lerp_table(A4_EAST_Z, x)
                z_road = z_road * (1.0 - s_t) + z_tgt * s_t
            pts.append([x, y_adj, z_road])
        add_road_ribbon(ob_kreuz, pts, 650.0, "M_Asphalt_A72_Autobahn_GE113",
                        uv_mode="a72", add_markings=True, add_guardrails=True, z_bias=0.0)

# 1b. A72 through Kreuz (bridging OVER A4!). Clip NW dead stub at Y>=-118000.
a72_elev_pts = []
for w in data["A72"]:
    sp = fill_and_smooth_z(w["pts_z"], 8)
    for seg in clip_polyline_pred(
        sp,
        lambda p: (-530000.0 <= p[0] <= -460000.0 and -113800.0 <= p[1] <= -5000.0)
    ):
        pts = []
        bmask = []
        for x, y, z in seg:
            dz = a72_bridge_dz(x, y)
            # Base Z near A4 should reference A4 Z so headroom is guaranteed >= 680cm!
            az, da4 = a4_z_at(x, y)
            z_base = z + 65.0
            if da4 < 22000.0:
                w_a4 = cosine_bell(da4, 22000.0)
                z_base = z_base * (1.0 - w_a4) + az * w_a4
            z_final = z_base + dz
            # South join: blend onto CRO_ChemnitzWest_Roads Z for Y=-45000..-8000
            if y > -52000.0:
                t = max(0.0, min(1.0, (y - (-52000.0)) / 8000.0))
                s_t = t * t * (3.0 - 2.0 * t)
                z_final = z_final * (1.0 - s_t) + lerp_table(A72_SOUTH_Z, y) * s_t
            pts.append([x, y, z_final])
            bmask.append(dz > 260.0)
            a72_elev_pts.append((x, y, z_final, dz))
        add_road_ribbon(ob_kreuz, pts, 550.0, "M_Asphalt_A72_Autobahn_GE113",
                        uv_mode="a72", add_markings=True, add_guardrails=True, bridge_mask=bmask, z_bias=2.0)

# 1c. Large C2 Autobahn bow from A72 Kreuz exit to SM_A72_Ext_Road_00
# Live exit centerline ~(-506600,-112000). Live Ext_Road_00 at Y=-150000:
# west carriageway X=-497400..-496000, east X=-495650..-494250, centerX=-495825, Z=2182.1
p0 = (-506600.0, -112000.0)
z0_a72 = nearest_z(p0[0], p0[1]) + 65.0 + a72_bridge_dz(p0[0], p0[1])
if a72_elev_pts:
    best = min(a72_elev_pts, key=lambda q: (q[0] - p0[0]) ** 2 + (q[1] - p0[1]) ** 2)
    if math.hypot(best[0] - p0[0], best[1] - p0[1]) < 8000.0:
        z0_a72 = best[2]
# Live deck at the exit is ~3004 west / ~3012 east. Match that surface, not the higher OSM estimate.
z0_a72 = 3006.0
# Terrain samples along the NW corridor (editor line traces with roads disabled).
BOW_TERRAIN = [
    (-508500.0, -112000.0, 2320.9), (-510328.0, -115164.0, 2298.7),
    (-511200.0, -116500.0, 2288.2), (-515800.0, -122500.0, 2236.8),
    (-518356.0, -125919.0, 2217.9), (-520500.0, -129500.0, 2213.8),
    (-521800.0, -136800.0, 2182.8), (-517200.0, -143200.0, 2163.1),
    (-509400.0, -147400.0, 2149.2), (-501200.0, -149400.0, 2147.7),
    (-495850.0, -150000.0, 2147.9), (-495650.0, -150950.0, 2127.1),
]
def bow_terrain_z(x, y):
    best_d = 1e18
    best_z = 2160.0
    for tx, ty, tz in BOW_TERRAIN:
        d = (tx - x) ** 2 + (ty - y) ** 2
        if d < best_d:
            best_d = d
            best_z = tz
    return best_z

bow_xy = [
    (-506600.0, -112000.0),
    (-509200.0, -115400.0),
    (-513400.0, -120600.0),
    (-517800.0, -127200.0),
    (-521400.0, -134000.0),
    (-520200.0, -140200.0),
    (-514200.0, -145400.0),
    (-505600.0, -148600.0),
    (-498200.0, -149650.0),
    (-495825.0, -150000.0),  # join SM_A72_Ext_Road_00 center
    (-495600.0, -151050.0),  # ~10.5m overlap north along live A72 tangent
]
xy_pts = sample_catmull(bow_xy, samples_per_seg=12)
# Arc-length Z: leave the bridge deck, descend at <=2.2%, stay >= terrain+55,
# then match the live A72 Z through the join.
A72_JOIN_Z = [(-151050.0, 2176.0), (-150500.0, 2179.2), (-150000.0, 2182.1),
              (-149500.0, 2185.0), (-149000.0, 2187.9), (-148600.0, 2189.2)]
conn_pts = []
s_acc = [0.0]
for i, (cx, cy) in enumerate(xy_pts):
    if i:
        s_acc.append(s_acc[-1] + math.hypot(cx - xy_pts[i-1][0], cy - xy_pts[i-1][1]))
    conn_pts.append([cx, cy, z0_a72])
nxy = len(conn_pts)
join_i = nxy - 1
for i, p in enumerate(conn_pts):
    if p[1] <= -148600.0:
        join_i = i
        break
max_g = 0.020
# Forward descent from the deck, limited by grade and held above terrain until the join ease.
for i in range(1, join_i):
    ds = s_acc[i] - s_acc[i-1]
    floor_z = bow_terrain_z(conn_pts[i][0], conn_pts[i][1]) + 55.0
    target = max(floor_z, 2189.2)
    conn_pts[i][2] = max(target, conn_pts[i-1][2] - max_g * ds)
    conn_pts[i][2] = min(conn_pts[i][2], conn_pts[i-1][2] + max_g * ds)
# Join and overlap follow the live A72 surface.
for i in range(join_i, nxy):
    conn_pts[i][2] = lerp_table(A72_JOIN_Z, conn_pts[i][1])
# Ease the last approach into the join without exceeding the grade limit.
for i in range(join_i - 1, 0, -1):
    ds = s_acc[i+1] - s_acc[i]
    lo = conn_pts[i+1][2] - max_g * ds
    hi = conn_pts[i+1][2] + max_g * ds
    if conn_pts[i][2] < lo or conn_pts[i][2] > hi:
        conn_pts[i][2] = min(hi, max(lo, conn_pts[i][2]))
    floor_z = bow_terrain_z(conn_pts[i][0], conn_pts[i][1]) + 55.0
    if conn_pts[i][1] > -148200.0:
        conn_pts[i][2] = max(conn_pts[i][2], floor_z)
conn_pts[0][2] = z0_a72
# Continue the exit grade for the first 18 m so the bow does not step up off the deck.
for i in range(1, nxy):
    if s_acc[i] > 1800.0:
        break
    conn_pts[i][2] = z0_a72 - 0.012 * s_acc[i]
# Re-apply forward grade from the fixed start so the backward ease cannot steepen the exit.
for i in range(1, nxy):
    ds = max(1.0, s_acc[i] - s_acc[i-1])
    lo = conn_pts[i-1][2] - max_g * ds
    hi = conn_pts[i-1][2] + max_g * ds
    if i < join_i:
        conn_pts[i][2] = min(hi, max(lo, conn_pts[i][2]))
    else:
        # Keep the measured join surface; the ease above must already be inside the grade.
        conn_pts[i][2] = lerp_table(A72_JOIN_Z, conn_pts[i][1])
print("A72 bow points:", len(conn_pts), "start", conn_pts[0], "end", conn_pts[-1], "z0", z0_a72, "join_i", join_i)

def offset_conn(pts, dist):
    out = []
    n = len(pts)
    for i, (x, y, z) in enumerate(pts):
        j0 = max(0, i - 1)
        j1 = min(n - 1, i + 1)
        dx = pts[j1][0] - pts[j0][0]
        dy = pts[j1][1] - pts[j0][1]
        L = math.hypot(dx, dy) or 1.0
        rx, ry = -dy / L, dx / L
        out.append([x + rx * dist, y + ry * dist, z])
    return out

# Dual carriageways, centers 17.5 m apart, each 14.8 m wide, matching SM_A72_Ext_Road_00.
# Outer skirts and outer guardrails only; the median stays open.
west_pts = offset_conn(conn_pts, -875.0)
east_pts = offset_conn(conn_pts, 875.0)
add_road_ribbon(ob_kreuz, west_pts, 740.0, "M_Asphalt_A72_Autobahn_GE113",
                uv_mode="a72", add_markings=True, add_guardrails=False,
                add_ground_guardrails=True, add_center_marking=False,
                skirt_drop=300.0, skirt_out=320.0, z_bias=0.0,
                skirt_left=True, skirt_right=False, guardrail_left=True, guardrail_right=False)
add_road_ribbon(ob_kreuz, east_pts, 740.0, "M_Asphalt_A72_Autobahn_GE113",
                uv_mode="a72", add_markings=True, add_guardrails=False,
                add_ground_guardrails=True, add_center_marking=False,
                skirt_drop=300.0, skirt_out=320.0, z_bias=0.0,
                skirt_left=False, skirt_right=True, guardrail_left=False, guardrail_right=True)

# 1d. All OSM motorway_link ramps at Kreuz Chemnitz
def nearest_a72_dz(x, y):
    best_d = 1e18; best_dz = 0.0
    for ax, ay, az, adz in a72_elev_pts:
        d = (ax - x)**2 + (ay - y)**2
        if d < best_d:
            best_d = d; best_dz = adz
    return best_dz, math.sqrt(best_d)

kreuz_ramp_cnt = 0
for w in data["motorway_link"]:
    if not any(math.hypot(x - KX, y - KY) < 72000 for x, y, _ in w["pts_z"]):
        continue
    sp = fill_and_smooth_z(w["pts_z"], 6)
    if len(sp) < 2: continue
    # Blind NW ramp remnant west of the new A72 bow (OSM 126714614).
    # North end ~(-521600,-117200) ends in empty terrain; south end merges into the A4 deck.
    if w["id"] == 126714614:
        continue
    # Drop ramp tails that followed the removed NW A72 stub
    clipped = []
    for seg in clip_polyline_pred(sp, lambda p: p[1] >= -125000.0):
        if len(seg) >= 2:
            clipped.append(seg)
    if not clipped:
        continue
    sp = max(clipped, key=len)
    # These west ramps duplicate the A4 lanes across the SM_A4_West_Road join and sit ~45 cm high.
    if w["id"] in (4729212, 253594451):
        kept = [p for p in sp if p[0] >= -543000.0]
        if len(kept) < 2:
            continue
        sp = kept
    # Drop NW ramp tails that continued onto the removed A72 stub and now end blindly.
    kept = [p for p in sp if not (p[1] < -118000.0 and p[0] < -512000.0)]
    if len(kept) < 2:
        continue
    sp = kept
    kreuz_ramp_cnt += 1
    lanes = int(w["lanes"]) if str(w["lanes"]).isdigit() else 1
    hw = 480.0 if lanes >= 2 else 390.0
    is_cd_bridge = w["id"] in (17571002, 17571008)
    # Endpoint elevation matching
    dz_start, d0 = nearest_a72_dz(sp[0][0], sp[0][1])
    dz_end, d1 = nearest_a72_dz(sp[-1][0], sp[-1][1])
    dz0 = dz_start if d0 < 3500.0 else 0.0
    dz1 = dz_end if d1 < 3500.0 else 0.0
    # Compute arc-length parameter u in [0..1]
    s_acc = [0.0]
    for i in range(1, len(sp)):
        s_acc.append(s_acc[-1] + math.hypot(sp[i][0]-sp[i-1][0], sp[i][1]-sp[i-1][1]))
    tot_s = s_acc[-1] or 1.0
    pts = []
    bmask = []
    for i, (x, y, z) in enumerate(sp):
        u = s_acc[i] / tot_s
        su = u * u * (3.0 - 2.0 * u)
        if is_cd_bridge:
            dz = a72_bridge_dz(x, y)
        else:
            dz = dz0 * (1.0 - su) + dz1 * su
            # If OSM marks this ramp as bridge=yes (e.g. id=4231074, 4684023), add smooth bridge clearance if crossing A4
            if w["bridge"] == "yes":
                _, da4 = a4_z_at(x, y)
                if da4 < 12000.0:
                    dz = max(dz, 660.0 * cosine_bell(da4, 12000.0))
        z_final = z + 65.0 + dz
        pts.append([x, y, z_final])
        bmask.append(dz > 260.0)
    add_road_ribbon(ob_kreuz, pts, hw, "M_Asphalt_A72_Autobahn_GE113",
                    uv_mode="a72", add_markings=True, add_guardrails=False, bridge_mask=bmask, z_bias=-1.5)

print("Kreuz ramps built:", kreuz_ramp_cnt)
ob_kreuz.write(os.path.join(out_dir, "SM_KreuzChemnitz_OSM_GE132.obj"))

# ==============================================================================
# 2. BUILD SM_LeipzigerStr_OSM_GE132.obj (Build before AS Mitte ramps so ramps match bridge Z!)
# ==============================================================================
ob_leip = ObjBuilder()
leip_elev_pts = []

for w in data["Leipziger"]:
    sp = fill_and_smooth_z(w["pts_z"], 8)
    for seg in clip_polyline(sp, -482000, -167000, -272000, -90000):
        oneway = (w.get("oneway", "") == "yes")
        lanes = int(w["lanes"]) if str(w["lanes"]).isdigit() else (2 if oneway else 4)
        hw = 480.0 if oneway else 700.0
        uv_m = "b95_half" if oneway else "b95_full"
        pts = []
        bmask = []
        for x, y, z in seg:
            dz = mitte_bridge_dz(x, y)
            az, da4 = a4_z_at(x, y)
            z_base = z + 65.0
            if da4 < 18000.0 and math.hypot(x - MX, y - MY) < 26000.0:
                w_a4 = cosine_bell(da4, 18000.0)
                z_base = z_base * (1.0 - w_a4) + az * w_a4
            z_final = z_base + dz
            pts.append([x, y, z_final])
            bmask.append(dz > 260.0)
            leip_elev_pts.append((x, y, z_final, dz))
        add_road_ribbon(ob_leip, pts, hw, "M_B95_Asphalt_4Lane_GE116",
                        uv_mode=uv_m, add_markings=False, add_guardrails=any(bmask),
                        bridge_mask=bmask, add_curbs=True, z_bias=2.5)

ob_leip.write(os.path.join(out_dir, "SM_LeipzigerStr_OSM_GE132.obj"))

# ==============================================================================
# 3. BUILD SM_A4_Complete_OSM_GE132.obj (A4 from Kreuz to NE edge + AS Chemnitz-Mitte ramps)
# ==============================================================================
ob_a4 = ObjBuilder()

# 3a. A4 from X=-448000 to NE terrain boundary X=-220000
for w in data["A4"]:
    sp = fill_and_smooth_z(w["pts_z"], 8)
    for seg in clip_polyline(sp, -448000, -219000, -276000, -100000):
        pts = [[x, y, z + 65.0] for x, y, z in seg]
        add_road_ribbon(ob_a4, pts, 650.0, "M_Asphalt_A72_Autobahn_GE113",
                        uv_mode="a72", add_markings=True, add_guardrails=True, z_bias=0.0)

# 3b. All OSM motorway_link ramps at AS Chemnitz-Mitte
def nearest_leip_dz(x, y):
    best_d = 1e18; best_dz = 0.0
    for lx, ly, lz, ldz in leip_elev_pts:
        d = (lx - x)**2 + (ly - y)**2
        if d < best_d:
            best_d = d; best_dz = ldz
    return best_dz, math.sqrt(best_d)

mitte_ramp_cnt = 0
for w in data["motorway_link"]:
    if not any(math.hypot(x - MX, y - MY) < 62000 for x, y, _ in w["pts_z"]):
        continue
    sp = fill_and_smooth_z(w["pts_z"], 6)
    if len(sp) < 2: continue
    mitte_ramp_cnt += 1
    lanes = int(w["lanes"]) if str(w["lanes"]).isdigit() else 1
    hw = 450.0 if lanes >= 2 else 380.0
    dz_start, d0 = nearest_leip_dz(sp[0][0], sp[0][1])
    dz_end, d1 = nearest_leip_dz(sp[-1][0], sp[-1][1])
    dz0 = dz_start if d0 < 3500.0 else 0.0
    dz1 = dz_end if d1 < 3500.0 else 0.0
    s_acc = [0.0]
    for i in range(1, len(sp)):
        s_acc.append(s_acc[-1] + math.hypot(sp[i][0]-sp[i-1][0], sp[i][1]-sp[i-1][1]))
    tot_s = s_acc[-1] or 1.0
    pts = []
    bmask = []
    for i, (x, y, z) in enumerate(sp):
        u = s_acc[i] / tot_s
        su = u * u * (3.0 - 2.0 * u)
        dz = dz0 * (1.0 - su) + dz1 * su
        z_final = z + 65.0 + dz
        pts.append([x, y, z_final])
        bmask.append(dz > 260.0)
    add_road_ribbon(ob_a4, pts, hw, "M_Asphalt_A72_Autobahn_GE113",
                    uv_mode="a72", add_markings=True, add_guardrails=False, bridge_mask=bmask, z_bias=-1.5)

print("AS Chemnitz-Mitte ramps built:", mitte_ramp_cnt)
ob_a4.write(os.path.join(out_dir, "SM_A4_Complete_OSM_GE132.obj"))
print("ALL 3 OSM MESHES GENERATED SUCCESSFULLY")

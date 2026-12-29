
import glob, os, struct, json, math

def read_glb_positions(path):
    with open(path, "rb") as f:
        magic, ver, length = struct.unpack("<4sII", f.read(12))
        assert magic == b"glTF"
        json_chunk = None
        bin_chunk = None
        while f.tell() < length:
            clen, ctype = struct.unpack("<I4s", f.read(8))
            cdata = f.read(clen)
            if ctype == b"JSON":
                json_chunk = json.loads(cdata.decode("utf-8"))
            elif ctype == b"BIN\x00":
                bin_chunk = cdata
    pts = []
    # Note: glTF is Y-up (X right, Y up, Z forward). Let's collect raw (x,y,z) and check bounds!
    acc_list = json_chunk.get("accessors", [])
    bv_list = json_chunk.get("bufferViews", [])
    for mesh in json_chunk.get("meshes", []):
        for prim in mesh.get("primitives", []):
            pos_idx = prim.get("attributes", {}).get("POSITION")
            if pos_idx is None: continue
            acc = acc_list[pos_idx]
            bv = bv_list[acc["bufferView"]]
            offset = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
            stride = bv.get("byteStride", 12)
            cnt = acc["count"]
            for i in range(cnt):
                x, y, z = struct.unpack_from("<fff", bin_chunk, offset + i * stride)
                pts.append((x, y, z))
    return pts

out = {}
for p in sorted(glob.glob(r"D:\SektorC\Assets\04_Requisiten_v4\meshes\SM_Strassenlaterne*.glb")):
    nm = os.path.splitext(os.path.basename(p))[0]
    pts = read_glb_positions(p)
    xs = [q[0] for q in pts]; ys = [q[1] for q in pts]; zs = [q[2] for q in pts]
    # glTF is Y-up: height is Y, horizontal is (X, Z)
    # Wait: check whether Y or Z is height!
    y_span = max(ys) - min(ys)
    z_span = max(zs) - min(zs)
    if y_span > z_span:
        # glTF Y-up -> convert to Z-up: h = y, hx = x, hy = -z (or z)
        # We'll compare bbox with UE bbox to be 100% certain of X/Y sign!
        h_pts = [(q[0], q[2], q[1]) for q in pts]
    else:
        h_pts = pts
    # Analyze mast slice at height 0.3m to 2.5m
    sl = [q for q in h_pts if 0.3 <= q[2] <= 2.5]
    cx = sum(q[0] for q in sl)/len(sl) if sl else 0
    cy = sum(q[1] for q in sl)/len(sl) if sl else 0
    ds = sorted(math.hypot(q[0]-cx, q[1]-cy) for q in sl)
    n = len(ds)
    # Also find where the arm starts: scan height slices of 0.25m from 0.5m upwards, find highest Z where max_r <= 0.20m
    mast_top = 0.0
    max_h = max(q[2] for q in h_pts)
    z_cur = 0.5
    while z_cur < max_h:
        s2 = [q for q in h_pts if z_cur <= q[2] < z_cur + 0.25]
        if s2:
            rmax = max(math.hypot(q[0]-cx, q[1]-cy) for q in s2)
            if rmax <= 0.22:
                mast_top = z_cur + 0.25
            else:
                break
        z_cur += 0.25
    out[nm] = {
        "n_verts": len(pts),
        "raw_bbox_min": [round(min(xs)*100,1), round(min(ys)*100,1), round(min(zs)*100,1)],
        "raw_bbox_max": [round(max(xs)*100,1), round(max(ys)*100,1), round(max(zs)*100,1)],
        "y_up": y_span > z_span,
        "mast_03_25_cm": {
            "n": n, "cx": round(cx*100,1), "cy": round(cy*100,1),
            "r_med": round(ds[n//2]*100,1) if n else 0,
            "r_p90": round(ds[int(n*0.9)]*100,1) if n else 0,
            "r_max": round(ds[-1]*100,1) if n else 0,
        },
        "mast_top_cm": round(mast_top*100,1),
        "total_h_cm": round(max_h*100,1),
    }

print(json.dumps(out, indent=2))

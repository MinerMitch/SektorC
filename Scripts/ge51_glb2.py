
import glob, os, struct, json
def read_glb(path):
    with open(path, "rb") as f:
        f.read(12)
        jc = bc = None
        f.seek(0, 2); end = f.tell(); f.seek(12)
        while f.tell() < end:
            clen, ctype = struct.unpack("<I4s", f.read(8))
            cd = f.read(clen)
            if ctype == b"JSON": jc = json.loads(cd.decode())
            elif ctype == b"BIN\x00": bc = cd
    pts = []
    for m in jc.get("meshes", []):
        for pr in m.get("primitives", []):
            pi = pr.get("attributes", {}).get("POSITION")
            if pi is None: continue
            acc = jc["accessors"][pi]; bv = jc["bufferViews"][acc["bufferView"]]
            off = bv.get("byteOffset",0) + acc.get("byteOffset",0)
            st = bv.get("byteStride", 12)
            for i in range(acc["count"]):
                x,y,z = struct.unpack_from("<fff", bc, off + i*st)
                pts.append((x*100, z*100, y*100))
    return pts

out = {}
for p in sorted(glob.glob(r"D:\SektorC\Assets\04_Requisiten_v4\meshes\SM_Strassenlaterne*.glb")):
    nm = os.path.splitext(os.path.basename(p))[0]
    pts = read_glb(p)
    # Check vertices with z <= 350cm
    sl = [q for q in pts if 0.0 <= q[2] <= 350.0]
    # Also check z in [20, 350] (above base flange if any)
    sl_hi = [q for q in pts if 20.0 <= q[2] <= 350.0]
    def rng(arr):
        if not arr: return None
        xs = [q[0] for q in arr]; ys = [q[1] for q in arr]
        return {"n": len(arr), "x": [round(min(xs),1), round(max(xs),1)], "y": [round(min(ys),1), round(max(ys),1)],
                "cx": round((min(xs)+max(xs))/2,1), "cy": round((min(ys)+max(ys))/2,1),
                "rx": round((max(xs)-min(xs))/2,1), "ry": round((max(ys)-min(ys))/2,1)}
    out[nm] = {"z_0_350": rng(sl), "z_20_350": rng(sl_hi)}
print("GLB_EXACT:" + json.dumps(out, indent=2))

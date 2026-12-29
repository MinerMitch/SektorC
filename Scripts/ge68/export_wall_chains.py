
import unreal, json, math

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
all_actors = eas.get_all_level_actors()

ROAD_LABEL = "SM_Strassen_Fahrbahn_v6"
WATER_LABEL = "SM_Karte_v5_Wasser"

ignore_actors = [
    a for a in all_actors
    if any(a.get_actor_label().startswith(p) for p in (
        "HISM_", "SC_PCG", "Schild_", "BP_", "SC_Cam_", "SC_NPC_", "SC_Schneefall", "SM_Mauern_Glatt"
    ))
]

def is_building(lbl):
    return lbl.startswith("SM_Gebaeude_") or lbl.startswith("SM_Landmark_")

def trace_ground(x, y, z_hint=2000.0):
    res = unreal.SystemLibrary.line_trace_single(
        world,
        unreal.Vector(x, y, z_hint + 3000.0),
        unreal.Vector(x, y, z_hint - 4000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        False, ignore_actors, unreal.DrawDebugTrace.NONE, True
    )
    if res:
        t = res.to_tuple()
        if t[0]:
            lbl = t[9].get_actor_label() if t[9] else ""
            return t[5].z, lbl
    return None, ""

def build_chains_from_hism(actor_label, is_large):
    actor = next((a for a in all_actors if a.get_actor_label() == actor_label), None)
    comp = actor.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)[0]
    cnt = comp.get_instance_count()
    
    # Extract segments with exact centerline endpoints p0->p1 (using scale_x * 100cm half-length)
    segs = []
    for i in range(cnt):
        t = comp.get_instance_transform(i, True)
        loc = t.translation
        rot = t.rotation.rotator()
        scl = t.scale3d
        rad = math.radians(rot.yaw)
        fx, fy = math.cos(rad), math.sin(rad)
        half = scl.x * 100.0
        p0 = (loc.x - fx * half, loc.y - fy * half, loc.z)
        p1 = (loc.x + fx * half, loc.y + fy * half, loc.z)
        segs.append({
            "idx": i,
            "p0": p0,
            "p1": p1,
            "yaw": rot.yaw,
            "fx": fx, "fy": fy,
            "len": half * 2.0,
            "z_orig": loc.z,
        })
    
    # Build chains greedily by matching endpoints within 65 cm in XY
    # Prefer continuing in the same direction (smallest angle change)
    used = [False] * len(segs)
    chains = []
    
    def dist_xy(a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1])
    
    # Build adjacency to start from degree-1 endpoints first (so chains don't get split in the middle)
    deg = [0] * len(segs)
    for i in range(len(segs)):
        for j in range(i+1, len(segs)):
            d = min(
                dist_xy(segs[i]["p0"], segs[j]["p0"]),
                dist_xy(segs[i]["p0"], segs[j]["p1"]),
                dist_xy(segs[i]["p1"], segs[j]["p0"]),
                dist_xy(segs[i]["p1"], segs[j]["p1"]),
            )
            if d < 65.0:
                deg[i] += 1
                deg[j] += 1
    
    order = sorted(range(len(segs)), key=lambda i: deg[i])
    
    for start_idx in order:
        if used[start_idx]:
            continue
        used[start_idx] = True
        s0 = segs[start_idx]
        # Chain is list of directed segments: (p_start, p_end, seg_idx)
        chain = [(s0["p0"], s0["p1"], start_idx)]
        
        # Extend forward
        while True:
            cur_end = chain[-1][1]
            cur_start = chain[-1][0]
            dx = cur_end[0] - cur_start[0]
            dy = cur_end[1] - cur_start[1]
            clen = math.hypot(dx, dy) + 1e-6
            cdx, cdy = dx / clen, dy / clen
            
            best = None
            best_score = 1e9
            for j, sj in enumerate(segs):
                if used[j]:
                    continue
                for (pa, pb) in ((sj["p0"], sj["p1"]), (sj["p1"], sj["p0"])):
                    d = dist_xy(cur_end, pa)
                    if d < 65.0:
                        ndx, ndy = pb[0] - pa[0], pb[1] - pa[1]
                        nlen = math.hypot(ndx, ndy) + 1e-6
                        dot = (cdx * ndx + cdy * ndy) / nlen
                        if dot > -0.65:  # avoid U-turn back onto self
                            score = d + (1.0 - dot) * 40.0
                            if score < best_score:
                                best_score = score
                                best = (j, pa, pb)
            if best is None:
                break
            j, pa, pb = best
            used[j] = True
            chain.append((pa, pb, j))
        
        # Extend backward
        while True:
            cur_start = chain[0][0]
            cur_end = chain[0][1]
            dx = cur_end[0] - cur_start[0]
            dy = cur_end[1] - cur_start[1]
            clen = math.hypot(dx, dy) + 1e-6
            cdx, cdy = dx / clen, dy / clen
            
            best = None
            best_score = 1e9
            for j, sj in enumerate(segs):
                if used[j]:
                    continue
                for (pa, pb) in ((sj["p0"], sj["p1"]), (sj["p1"], sj["p0"])):
                    d = dist_xy(cur_start, pb)
                    if d < 65.0:
                        ndx, ndy = pb[0] - pa[0], pb[1] - pa[1]
                        nlen = math.hypot(ndx, ndy) + 1e-6
                        dot = (cdx * ndx + cdy * ndy) / nlen
                        if dot > -0.65:
                            score = d + (1.0 - dot) * 40.0
                            if score < best_score:
                                best_score = score
                                best = (j, pa, pb)
            if best is None:
                break
            j, pa, pb = best
            used[j] = True
            chain.insert(0, (pa, pb, j))
        
        # Build welded polyline vertices from chain
        pts_xy = []
        pts_zhint = []
        pts_xy.append((chain[0][0][0], chain[0][0][1]))
        pts_zhint.append(chain[0][0][2])
        for k in range(len(chain) - 1):
            # Weld junction midpoint
            mx = 0.5 * (chain[k][1][0] + chain[k+1][0][0])
            my = 0.5 * (chain[k][1][1] + chain[k+1][0][1])
            mz = 0.5 * (chain[k][1][2] + chain[k+1][0][2])
            pts_xy.append((mx, my))
            pts_zhint.append(mz)
        pts_xy.append((chain[-1][1][0], chain[-1][1][1]))
        pts_zhint.append(chain[-1][1][2])
        
        # Resample each segment at ~65 cm intervals so steep slope curvature is captured smoothly
        dense_pts = []
        for k in range(len(pts_xy) - 1):
            x0, y0 = pts_xy[k]
            x1, y1 = pts_xy[k+1]
            zh0, zh1 = pts_zhint[k], pts_zhint[k+1]
            seg_len = math.hypot(x1 - x0, y1 - y0)
            n_sub = max(1, int(round(seg_len / 65.0)))
            is_corner = False
            if k > 0:
                px, py = pts_xy[k-1]
                v0x, v0y = x0 - px, y0 - py
                v1x, v1y = x1 - x0, y1 - y0
                l0 = math.hypot(v0x, v0y) + 1e-6
                l1 = math.hypot(v1x, v1y) + 1e-6
                dot = max(-1.0, min(1.0, (v0x*v1x + v0y*v1y)/(l0*l1)))
                if math.degrees(math.acos(dot)) > 20.0:
                    is_corner = True
            for s in range(n_sub):
                t = s / float(n_sub)
                dense_pts.append({
                    "x": x0 + (x1 - x0) * t,
                    "y": y0 + (y1 - y0) * t,
                    "zh": zh0 + (zh1 - zh0) * t,
                    "corner": (s == 0 and (k == 0 or is_corner)),
                })
        dense_pts.append({
            "x": pts_xy[-1][0],
            "y": pts_xy[-1][1],
            "zh": pts_zhint[-1],
            "corner": True,
        })
        
        # Trace exact ground height + lateral uphill/downhill height at every dense point
        n_d = len(dense_pts)
        raw_z = [None] * n_d
        min_z = [None] * n_d
        for k, dp in enumerate(dense_pts):
            # Tangent for lateral normal
            if k == 0:
                tx, ty = dense_pts[1]["x"] - dp["x"], dense_pts[1]["y"] - dp["y"]
            elif k == n_d - 1:
                tx, ty = dp["x"] - dense_pts[k-1]["x"], dp["y"] - dense_pts[k-1]["y"]
            else:
                tx, ty = dense_pts[k+1]["x"] - dense_pts[k-1]["x"], dense_pts[k+1]["y"] - dense_pts[k-1]["y"]
            tl = math.hypot(tx, ty) + 1e-6
            nx, ny = -ty / tl, tx / tl
            
            zc, lc = trace_ground(dp["x"], dp["y"], dp["zh"])
            lat_d = 45.0 if is_large else 30.0
            zl, ll = trace_ground(dp["x"] + nx * lat_d, dp["y"] + ny * lat_d, dp["zh"])
            zr, lr = trace_ground(dp["x"] - nx * lat_d, dp["y"] - ny * lat_d, dp["zh"])
            
            valid = []
            if zc is not None and not is_building(lc) and lc != WATER_LABEL:
                valid.append(zc)
            if zl is not None and not is_building(ll) and ll != WATER_LABEL:
                valid.append(zl)
            if zr is not None and not is_building(lr) and lr != WATER_LABEL:
                valid.append(zr)
            
            if valid:
                if is_large:
                    # Retaining wall: follow centerline / slightly uphill so crown stays above slope
                    raw_z[k] = (zc if (zc is not None and not is_building(lc)) else max(valid)) - 12.0
                    min_z[k] = min(valid)
                else:
                    raw_z[k] = (zc if (zc is not None and not is_building(lc)) else (sum(valid)/len(valid))) - 6.0
                    min_z[k] = min(valid)
        
        # Fill any missing trace values by linear interpolation (or zh fallback)
        for k in range(n_d):
            if raw_z[k] is None:
                # find nearest left and right valid
                li = next((i for i in range(k-1, -1, -1) if raw_z[i] is not None), None)
                ri = next((i for i in range(k+1, n_d) if raw_z[i] is not None), None)
                if li is not None and ri is not None:
                    t = (k - li) / float(ri - li)
                    raw_z[k] = raw_z[li] * (1 - t) + raw_z[ri] * t
                    min_z[k] = min_z[li] * (1 - t) + min_z[ri] * t
                elif li is not None:
                    raw_z[k] = raw_z[li]
                    min_z[k] = min_z[li]
                elif ri is not None:
                    raw_z[k] = raw_z[ri]
                    min_z[k] = min_z[ri]
                else:
                    raw_z[k] = dense_pts[k]["zh"]
                    min_z[k] = dense_pts[k]["zh"]
        
        # Gentle 3-pass smoothing on Z (preserves endpoints, eliminates jagged micro-steps)
        smooth_z = list(raw_z)
        for _ in range(3):
            nxt = list(smooth_z)
            for k in range(1, n_d - 1):
                nxt[k] = 0.25 * smooth_z[k-1] + 0.50 * smooth_z[k] + 0.25 * smooth_z[k+1]
            smooth_z = nxt
        
        # Compute required foundation bottom depth (dz_bot relative to smooth_z[k]) so wall NEVER floats
        base_depth = 240.0 if is_large else 160.0
        out_pts = []
        for k, dp in enumerate(dense_pts):
            # Ensure bottom reaches at least 120 cm below min_z[k]
            req_bot_world = min(smooth_z[k] - base_depth, min_z[k] - 120.0)
            dz_bot = req_bot_world - smooth_z[k]
            out_pts.append({
                "x": round(dp["x"], 2),
                "y": round(dp["y"], 2),
                "z": round(smooth_z[k], 2),
                "dz_bot": round(dz_bot, 2),
                "corner": dp["corner"],
            })
        
        chains.append({
            "orig_seg_count": len(chain),
            "pts": out_pts,
        })
    
    total_segs = sum(c["orig_seg_count"] for c in chains)
    max_slope = 0.0
    for c in chains:
        pts = c["pts"]
        for k in range(len(pts)-1):
            dxy = math.hypot(pts[k+1]["x"]-pts[k]["x"], pts[k+1]["y"]-pts[k]["y"])
            dz = abs(pts[k+1]["z"]-pts[k]["z"])
            if dxy > 10.0:
                max_slope = max(max_slope, math.degrees(math.atan2(dz, dxy)))
    print(f"{actor_label}: {total_segs}/{cnt} segs -> {len(chains)} smooth chains, max_slope={max_slope:.1f} deg")
    return chains

result = {
    "Stuetzmauer": build_chains_from_hism("HISM_Schlossberg_v2_Stuetzmauer", True),
    "Mauer_Park": build_chains_from_hism("HISM_Schlossberg_v2_Mauer_Park", False),
    "Mauer_Vorgarten": build_chains_from_hism("HISM_Schlossberg_v2_Mauer_Vorgarten", False),
}

with open(r"D:\SektorC\Scripts\ge68\wall_chains.json", "w", encoding="utf-8") as f:
    json.dump(result, f)
print("SAVED wall_chains.json")


import unreal, json, math

ar = unreal.AssetRegistryHelpers.get_asset_registry()
es = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sm_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

def inspect_body(sm):
    bs = sm.get_editor_property("body_setup")
    if not bs:
        return {"body_setup": None}
    flag = str(bs.get_editor_property("collision_trace_flag"))
    ag = bs.get_editor_property("agg_geom")
    boxes = list(ag.get_editor_property("box_elems"))
    spheres = list(ag.get_editor_property("sphere_elems"))
    sphyls = list(ag.get_editor_property("sphyl_elems"))
    convex = list(ag.get_editor_property("convex_elems"))
    simple_cnt = sm_sub.get_simple_collision_count(sm)
    sphyl_info = []
    for s in sphyls[:5]:
        c = s.get_editor_property("center")
        sphyl_info.append({
            "c": [round(c.x,1), round(c.y,1), round(c.z,1)],
            "r": round(s.get_editor_property("radius"),1),
            "len": round(s.get_editor_property("length"),1)
        })
    box_info = []
    for b in boxes[:3]:
        c = b.get_editor_property("center")
        box_info.append({
            "c": [round(c.x,1), round(c.y,1), round(c.z,1)],
            "x": round(b.get_editor_property("x"),1),
            "y": round(b.get_editor_property("y"),1),
            "z": round(b.get_editor_property("z"),1)
        })
    bb = sm.get_bounding_box()
    return {
        "flag": flag,
        "simple_cnt": simple_cnt,
        "counts": {"box": len(boxes), "sphere": len(spheres), "sphyl": len(sphyls), "convex": len(convex)},
        "sphyls": sphyl_info,
        "boxes": box_info,
        "bbox_min": [round(bb.min.x,1), round(bb.min.y,1), round(bb.min.z,1)],
        "bbox_max": [round(bb.max.x,1), round(bb.max.y,1), round(bb.max.z,1)],
    }

def sample_mesh_slice(sm, z_lo_cm, z_hi_cm, r_max_cm=None):
    pts = []
    num_sec = sm.get_num_sections(0)
    for sec in range(num_sec):
        try:
            verts, tris, norms, uvs, tangs = unreal.KismetProceduralMeshLibrary.get_section_from_static_mesh(sm, 0, sec)
            for v in verts:
                if z_lo_cm <= v.z <= z_hi_cm:
                    if r_max_cm is None or math.hypot(v.x, v.y) <= r_max_cm:
                        pts.append((v.x, v.y, v.z))
        except Exception as e:
            return {"err": str(e)}
    if not pts:
        return {"n": 0, "num_sec": num_sec}
    cx = sum(p[0] for p in pts)/len(pts)
    cy = sum(p[1] for p in pts)/len(pts)
    ds = sorted(math.hypot(p[0]-cx, p[1]-cy) for p in pts)
    n = len(ds)
    return {
        "n": n, "num_sec": num_sec,
        "cx": round(cx,1), "cy": round(cy,1),
        "r_med": round(ds[n//2],1), "r_p75": round(ds[int(n*0.75)],1),
        "r_p90": round(ds[int(n*0.9)],1), "r_max": round(ds[-1],1)
    }

foliage_assets = ar.get_assets_by_path("/Game/SektorC/Foliage/Sommer", recursive=True)
trees = {}
for ad in foliage_assets:
    if str(ad.asset_class_path.asset_name) == "StaticMesh":
        sm = unreal.load_asset(str(ad.package_name))
        info = inspect_body(sm)
        info["ue_slice_40_220_r60"] = sample_mesh_slice(sm, 40.0, 220.0, 60.0)
        trees[str(ad.asset_name)] = info

all_assets = ar.get_assets_by_path("/Game/SektorC", recursive=True)
keywords = ("laterne", "lampe", "licht", "mast", "lamp", "streetlight", "leuchte")
lantern_assets = {}
for ad in all_assets:
    if str(ad.asset_class_path.asset_name) != "StaticMesh":
        continue
    nm = str(ad.asset_name).lower()
    if any(k in nm for k in keywords):
        sm = unreal.load_asset(str(ad.package_name))
        info = inspect_body(sm)
        info["pkg"] = str(ad.package_name)
        info["ue_slice_30_250"] = sample_mesh_slice(sm, 30.0, 250.0, None)
        info["ue_slice_30_200_r30"] = sample_mesh_slice(sm, 30.0, 200.0, 30.0)
        lantern_assets[str(ad.asset_name)] = info

world = unreal.EditorLevelLibrary.get_editor_world()
level_name = world.get_name() if world else "NONE"
tree_actors = []
lantern_actors = []
all_actors = es.get_all_level_actors()
for a in all_actors:
    lbl = a.get_actor_label()
    folder = str(a.get_folder_path())
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    for c in comps:
        sm = c.static_mesh
        if not sm:
            continue
        sm_name = sm.get_name()
        sm_path = sm.get_path_name()
        is_tree = "/Foliage/Sommer/" in sm_path or sm_name in trees
        is_lantern = any(k in sm_name.lower() for k in keywords) or any(k in lbl.lower() for k in keywords)
        if not (is_tree or is_lantern):
            continue
        prof = str(c.get_collision_profile_name())
        en = str(c.get_collision_enabled())
        entry = {
            "actor": lbl, "folder": folder, "comp": c.get_name(),
            "class": c.get_class().get_name(), "sm": sm_name,
            "profile": prof, "enabled": en
        }
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            cnt = c.get_instance_count()
            entry["instances"] = cnt
            if cnt > 0:
                sxs, szs = [], []
                step = max(1, cnt // 200)
                for i in range(0, cnt, step):
                    t = c.get_instance_transform(i, world_space=True)
                    sxs.append(t.scale3d.x)
                    szs.append(t.scale3d.z)
                entry["scale_xy"] = [round(min(sxs),2), round(sum(sxs)/len(sxs),2), round(max(sxs),2)]
                entry["scale_z"] = [round(min(szs),2), round(sum(szs)/len(szs),2), round(max(szs),2)]
        else:
            sc = a.get_actor_scale3d()
            entry["scale"] = [round(sc.x,2), round(sc.y,2), round(sc.z,2)]
        if is_tree:
            tree_actors.append(entry)
        if is_lantern:
            lantern_actors.append(entry)

print("PROBE_JSON_START")
print(json.dumps({
    "level": level_name,
    "total_actors": len(all_actors),
    "trees": trees,
    "lantern_assets": lantern_assets,
    "tree_actors": tree_actors,
    "lantern_actors": lantern_actors[:60],
    "lantern_actors_total": len(lantern_actors),
}, indent=2))
print("PROBE_JSON_END")

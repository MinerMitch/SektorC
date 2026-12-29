
import unreal, json, os

ar = unreal.AssetRegistryHelpers.get_asset_registry()
world = unreal.EditorLevelLibrary.get_editor_world()
actors = unreal.EditorLevelLibrary.get_all_level_actors()

out = {
    "world": world.get_path_name() if world else None,
    "actor_count": len(actors),
    "tree_meshes": [],
    "existing_season_mats": [],
    "landscape": [],
    "nwo_actors": [],
    "kern_strassen": [],
    "kern_gebaeude": [],
    "wasser_actors": [],
    "tree_hisms": [],
    "snow_actors": [],
    "lighting_actors": [],
    "mpc_params": {},
}

assets = ar.get_assets_by_path("/Game/SektorC", recursive=True)
for a in assets:
    pkg = str(a.package_name)
    cls = str(a.asset_class_path.asset_name)
    if cls == "StaticMesh" and any(k in pkg.lower() for k in ["baum", "gebuesch", "gras", "bush", "tree", "foliage", "blume", "schneewall"]):
        out["tree_meshes"].append(pkg)
    if cls in ("Material", "MaterialInstanceConstant", "MaterialParameterCollection") and any(k in pkg.lower() for k in ["sommer", "fruehling", "winter", "landscape", "wasser", "gebaeude", "dach", "fenster", "fahrbahn", "buergersteig", "bordstein", "gras", "daynight"]):
        out["existing_season_mats"].append((cls, pkg))

out["tree_meshes"].sort()
out["existing_season_mats"].sort()

# Check MPC_DayNight
for cls, pkg in out["existing_season_mats"]:
    if cls == "MaterialParameterCollection" and "daynight" in pkg.lower():
        mpc = unreal.EditorAssetLibrary.load_asset(pkg)
        if mpc:
            out["mpc_params"]["path"] = mpc.get_path_name()
            try:
                sp = mpc.get_editor_property("scalar_parameters")
                out["mpc_params"]["scalars"] = [(str(p.get_editor_property("parameter_name")), float(p.get_editor_property("default_value"))) for p in sp]
            except Exception as e:
                out["mpc_params"]["scalars_err"] = str(e)
            try:
                vp = mpc.get_editor_property("vector_parameters")
                out["mpc_params"]["vectors"] = [str(p.get_editor_property("parameter_name")) for p in vp]
            except Exception as e:
                out["mpc_params"]["vectors_err"] = str(e)
        break

def get_mats(comp):
    res = []
    try:
        for i in range(comp.get_num_materials()):
            m = comp.get_material(i)
            res.append((i, m.get_path_name() if m else None))
    except Exception:
        pass
    return res

for a in actors:
    lbl = a.get_actor_label()
    cls = a.get_class().get_name()
    folder = str(a.get_folder_path())
    ll = lbl.lower()
    fl = folder.lower()

    if "landscape" in cls.lower() or "landscape" in ll:
        mat = None
        try:
            m = a.get_editor_property("landscape_material")
            mat = m.get_path_name() if m else None
        except Exception:
            pass
        b_orig, b_ext = a.get_actor_bounds(False)
        out["landscape"].append({
            "label": lbl, "class": cls, "folder": folder, "mat": mat,
            "bounds_origin": [round(b_orig.x,1), round(b_orig.y,1), round(b_orig.z,1)],
            "bounds_extent": [round(b_ext.x,1), round(b_ext.y,1), round(b_ext.z,1)],
        })

    if "08_erweiterung_nwo" in fl or any(k in ll for k in ["gelaende_", "sm_strassen_", "sm_gebaeude_", "landmark_"]):
        hisms = a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if hisms:
            for h in hisms:
                sm = h.static_mesh.get_path_name() if h.static_mesh else None
                if sm and "schneewall" in sm.lower():
                    out["snow_actors"].append({"label": lbl, "folder": folder, "comp": h.get_name(), "mesh": sm, "count": h.get_instance_count()})
                elif sm and any(k in sm.lower() for k in ["baum", "gebuesch", "tree", "bush"]):
                    out["tree_hisms"].append({"label": lbl, "folder": folder, "comp": h.get_name(), "mesh": sm, "count": h.get_instance_count()})
        elif comps:
            info = {"label": lbl, "folder": folder, "class": cls, "comps": []}
            for c in comps:
                sm = c.static_mesh.get_path_name() if c.static_mesh else None
                info["comps"].append({"comp": c.get_name(), "mesh": sm, "mats": get_mats(c)})
            out["nwo_actors"].append(info)
        continue

    hisms = a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    if hisms:
        for h in hisms:
            sm = h.static_mesh.get_path_name() if h.static_mesh else None
            if sm and any(k in sm.lower() for k in ["baum", "gebuesch", "schneewall", "gras", "tree", "bush"]):
                target = out["snow_actors"] if "schneewall" in sm.lower() else out["tree_hisms"]
                target.append({"label": lbl, "folder": folder, "comp": h.get_name(), "mesh": sm, "count": h.get_instance_count()})

    if any(k in ll for k in ["wasser", "teich", "fluss", "chemnitz_fluss", "water"]):
        comps = a.get_components_by_class(unreal.MeshComponent)
        out["wasser_actors"].append({"label": lbl, "folder": folder, "class": cls, "mats": [get_mats(c) for c in comps]})

    if any(k in ll for k in ["schnee", "snow", "winter", "niagara"]):
        out["snow_actors"].append({"label": lbl, "folder": folder, "class": cls, "hidden": a.is_hidden_ed()})

    if cls in ("DirectionalLight", "SkyLight", "SkyAtmosphere", "ExponentialHeightFog", "PostProcessVolume") or "daynight" in ll or "daynight" in cls.lower():
        info = {"label": lbl, "folder": folder, "class": cls}
        if cls == "DirectionalLight":
            lc = a.light_component
            info["intensity"] = lc.intensity
            info["rot"] = [round(a.get_actor_rotation().pitch,1), round(a.get_actor_rotation().yaw,1), round(a.get_actor_rotation().roll,1)]
            info["color"] = [lc.light_color.r, lc.light_color.g, lc.light_color.b]
        elif cls == "SkyLight":
            info["intensity"] = a.light_component.intensity
        elif cls == "ExponentialHeightFog":
            fc = a.component
            info["density"] = fc.fog_density
        out["lighting_actors"].append(info)

    if any(k in fl for k in ["02_karte", "strassen", "gebaeude"]) or any(k in ll for k in ["strassen", "gebaeude", "buergersteig", "bordstein", "fahrbahn", "dach", "haus", "kirche"]):
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not hisms:
            mats_flat = []
            for c in comps:
                mats_flat.extend(get_mats(c))
            entry = {"label": lbl, "folder": folder, "mesh": comps[0].static_mesh.get_path_name() if comps[0].static_mesh else None, "mats": mats_flat[:16], "num_mats": len(mats_flat)}
            if any(k in ll for k in ["strass", "fahrbahn", "buerger", "bordstein", "gehweg"]):
                out["kern_strassen"].append(entry)
            else:
                out["kern_gebaeude"].append(entry)

os.makedirs(r"D:\SektorC\Scripts\ge80", exist_ok=True)
with open(r"D:\SektorC\Scripts\ge80\inventory.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("=== TREE MESHES ===")
for m in out["tree_meshes"]:
    print(" ", m)
print("=== SEASON MATS ===")
for cls, pkg in out["existing_season_mats"]:
    print(" ", cls, pkg)
print("=== LANDSCAPE ===")
print(json.dumps(out["landscape"], indent=1))
print("=== MPC ===")
print(json.dumps(out["mpc_params"], indent=1))
print("=== TREE HISMS ===")
for t in out["tree_hisms"]:
    print(" ", t["label"], "|", t["folder"], "|", t["count"], "|", t["mesh"])
print("=== SNOW ACTORS ===")
for s in out["snow_actors"]:
    print(" ", s)
print("=== WASSER ACTORS ===")
for w in out["wasser_actors"]:
    print(" ", w)
print("=== LIGHTING ===")
for l in out["lighting_actors"]:
    print(" ", l)
print("=== NWO ACTORS (count:", len(out["nwo_actors"]), ") ===")
for n in out["nwo_actors"]:
    print(" ", n["label"], "|", [(c["mesh"].split(".")[-1] if c["mesh"] else None, [(i, m.split(".")[-1] if m else None) for i, m in c["mats"]]) for c in n["comps"]])
print("=== KERN STRASSEN (count:", len(out["kern_strassen"]), ") ===")
for k in out["kern_strassen"]:
    print(" ", k["label"], "|", k["folder"], "|", [(i, m.split(".")[-1] if m else None) for i, m in k["mats"]])
print("=== KERN GEBAEUDE (count:", len(out["kern_gebaeude"]), ") ===")
for k in out["kern_gebaeude"]:
    print(" ", k["label"], "|", k["folder"], "| num_mats:", k["num_mats"], "|", [(i, m.split(".")[-1] if m else None) for i, m in k["mats"][:8]])

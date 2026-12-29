
import unreal, json

actors = unreal.EditorLevelLibrary.get_all_level_actors()
mat_usage = {} # mat_path -> list of (actor_label, folder, comp_name, slot_idx)
hism_list = []
snow_list = []
light_list = []
landscape_list = []

for a in actors:
    lbl = a.get_actor_label()
    cls = a.get_class().get_name()
    folder = str(a.get_folder_path())
    ll = lbl.lower()

    if "landscape" in cls.lower():
        m = a.get_editor_property("landscape_material")
        b_o, b_e = a.get_actor_bounds(False)
        landscape_list.append({
            "label": lbl, "mat": m.get_path_name() if m else None,
            "origin": [round(b_o.x,1), round(b_o.y,1), round(b_o.z,1)],
            "extent": [round(b_e.x,1), round(b_e.y,1), round(b_e.z,1)]
        })

    if cls in ("DirectionalLight", "SkyLight", "SkyAtmosphere", "ExponentialHeightFog", "PostProcessVolume") or "daynight" in ll or "daynight" in cls.lower() or "snowtrack" in cls.lower() or "snowtrack" in ll:
        info = {"label": lbl, "class": cls, "folder": folder}
        if cls == "DirectionalLight":
            lc = a.light_component
            r = a.get_actor_rotation()
            info["intensity"] = round(lc.intensity, 3)
            info["rot"] = [round(r.pitch,1), round(r.yaw,1), round(r.roll,1)]
            info["color"] = [lc.light_color.r, lc.light_color.g, lc.light_color.b]
        elif cls == "SkyLight":
            info["intensity"] = round(a.light_component.intensity, 3)
        elif cls == "ExponentialHeightFog":
            info["density"] = round(a.component.fog_density, 5)
        light_list.append(info)

    if any(k in ll for k in ["schnee", "snow", "niagara", "winter"]):
        snow_list.append({"label": lbl, "class": cls, "folder": folder, "hidden": a.is_hidden_ed()})

    for h in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
        sm = h.static_mesh.get_path_name() if h.static_mesh else None
        if sm and any(k in sm.lower() for k in ["baum", "gebuesch", "schneewall", "gras", "tree", "bush"]):
            hism_list.append({"label": lbl, "folder": folder, "comp": h.get_name(), "mesh": sm, "count": h.get_instance_count()})

    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if isinstance(c, unreal.HierarchicalInstancedStaticMeshComponent):
            continue
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            mp = m.get_path_name() if m else "NONE"
            if any(k in mp.lower() for k in ["winter", "schnee", "wasser", "fahrbahn", "buergersteig", "bordstein", "gebaeude", "dach", "fenster", "landscape", "gelaende", "asphalt", "wiese", "gras"]):
                mat_usage.setdefault(mp, []).append((lbl, folder, i))

print("=== LANDSCAPE ===")
for x in landscape_list: print(" ", x)
print("=== LIGHTING & MANAGERS ===")
for x in light_list: print(" ", x)
print("=== SNOW ACTORS ===")
for x in snow_list: print(" ", x)
print("=== TREE / SCHNEEWALL HISMS (total:", len(hism_list), ") ===")
for x in hism_list:
    print(f"  {x['label']} | {x['folder']} | n={x['count']} | {x['mesh'].split('/')[-1]}")
print("=== RELEVANT MATERIALS USED ON STATIC MESHES ===")
for mp, uses in sorted(mat_usage.items()):
    sample = uses[:3]
    print(f"  [{len(uses):4d} slots] {mp}  e.g. {sample}")

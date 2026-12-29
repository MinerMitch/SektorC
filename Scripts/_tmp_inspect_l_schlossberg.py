
import unreal, json

world = unreal.EditorLevelLibrary.get_editor_world()
actors = unreal.EditorLevelLibrary.get_all_level_actors()
print("WORLD:", world.get_name(), "TOTAL_ACTORS:", len(actors))

by_class = {}
interesting = []
landscape_info = []

for a in actors:
    cls = a.get_class().get_name()
    by_class[cls] = by_class.get(cls, 0) + 1
    lbl = a.get_actor_label()
    if cls in ("Landscape", "LandscapeProxy", "LandscapeStreamingProxy"):
        mat = a.get_editor_property("landscape_material")
        b_orig, b_ext = a.get_actor_bounds(False)
        landscape_info.append({
            "label": lbl, "class": cls,
            "mat": mat.get_path_name() if mat else None,
            "orig": [round(b_orig.x,1), round(b_orig.y,1), round(b_orig.z,1)],
            "ext": [round(b_ext.x,1), round(b_ext.y,1), round(b_ext.z,1)]
        })
    low = lbl.lower()
    if any(k in low for k in ["mauer", "wall", "zaun", "fence", "gelaend", "rail", "bank", "bench", "muell", "bin", "poller", "bollard", "req", "prop", "wiese", "gras", "park", "ufer", "trepp", "stair", "hecke", "hedge", "kasten", "schild", "laterne", "lamp", "daynight"]):
        comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        inst_total = sum(c.get_instance_count() for c in comps) if comps else 0
        meshes = []
        if comps:
            for c in comps:
                m = c.static_mesh
                if m:
                    meshes.append(f"{m.get_name()}({c.get_instance_count()})")
        else:
            smcs = a.get_components_by_class(unreal.StaticMeshComponent)
            for c in smcs:
                m = c.static_mesh
                if m:
                    meshes.append(m.get_name())
        loc = a.get_actor_location()
        interesting.append(f"{lbl} [{cls}] inst={inst_total} meshes={','.join(meshes[:4])} loc=({loc.x:.0f},{loc.y:.0f},{loc.z:.0f})")

print("CLASSES:", json.dumps(by_class))
print("LANDSCAPE:", json.dumps(landscape_info))
print("INTERESTING_COUNT:", len(interesting))
for row in sorted(interesting)[:120]:
    print(" ", row)


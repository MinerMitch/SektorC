
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab.startswith("SM_Gelaende"):
        c = a.get_components_by_class(unreal.StaticMeshComponent)[0]
        m = c.static_mesh
        ns = m.get_editor_property("nanite_settings")
        props = {}
        for p in ["fallback_target", "fallback_percent_triangles", "fallback_relative_error", "keep_percent_triangles"]:
            try: props[p] = ns.get_editor_property(p)
            except Exception as e: props[p] = "?"
        lods = None
        try: lods = m.get_num_lods()
        except Exception: pass
        tris = []
        try:
            for i in range(m.get_num_lods()):
                tris.append(m.get_num_triangles(i))
        except Exception as e: tris = str(e)[:50]
        nt = None
        try: nt = m.get_num_nanite_triangles() if hasattr(m, "get_num_nanite_triangles") else None
        except Exception: pass
        print(lab, m.get_path_name(), props, "lods", lods, tris, "naniteTris", nt)

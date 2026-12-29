
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab in ("SM_Gelaende_West", "SM_Gelaende_NordWest", "SM_Gelaende_Chemnitz_West"):
        c = a.get_components_by_class(unreal.StaticMeshComponent)[0]
        m = c.static_mesh
        ns = m.get_editor_property("nanite_settings")
        print(lab, ns.to_dict() if hasattr(ns, "to_dict") else ns)
        bs = m.get_editor_property("body_setup")
        print("  body", [p for p in dir(bs) if "coll" in p.lower() or "trace" in p.lower()])
        try: print("  lodforcoll", m.get_editor_property("lod_for_collision"))
        except Exception as e: print("  ", e)
        print("  verts lod0", m.get_num_vertices(0))

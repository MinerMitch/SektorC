
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab.startswith("SM_Gelaende") or lab in ("GE118_LeipzigerStr_Asphalt_Ribbon", "CRO_NWO_Roads_Overlay", "CRO_ChemnitzWest_Roads"):
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m = c.static_mesh
            bs = m.get_editor_property("body_setup") if m else None
            flag = None
            try: flag = bs.get_editor_property("collision_trace_flag")
            except Exception as e: flag = str(e)[:60]
            nan = None
            try: nan = m.get_editor_property("nanite_settings").get_editor_property("enabled")
            except Exception as e: nan = str(e)[:40]
            print(lab, m.get_name(), "trace", flag, "nanite", nan, "comp_trace", c.get_editor_property("use_default_collision") if True else "")

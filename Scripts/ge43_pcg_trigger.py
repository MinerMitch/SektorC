import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == "SC_PCG_Schlossberg_Gras":
        pcg_comp = a.get_editor_property("pcg_component")
        pcg_comp.regenerate_in_editor()
        print("CALLED regenerate_in_editor()")
        break

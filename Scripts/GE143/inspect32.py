import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "HISM_GTA_Bruecken_Fussgaenger":
        c = a.get_components_by_class(unreal.InstancedStaticMeshComponent)[0]
        print([m for m in dir(c) if "instance" in m.lower() or "transform" in m.lower()])
        print(c.get_collision_enabled())

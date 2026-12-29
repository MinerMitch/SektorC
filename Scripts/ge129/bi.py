import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if "Offroad" in a.get_actor_label() or a.get_actor_label() == "BP_Auto_Salzstrasse37":
        m = a.get_component_by_class(unreal.SkeletalMeshComponent)
        print("==", a.get_actor_label())
        print([n for n in dir(m) if "body" in n.lower() or "colli" in n.lower()])
        for b in ["OffroadCar", "PhysWheel_FL", "PhysWheel_FR", "PhysWheel_BL", "PhysWheel_BR", "Root", "Phys_Wheel_FL"]:
            try:
                bi = m.get_body_instance(b)
                if bi:
                    print("  ", b, bi.get_editor_property("collision_enabled"), bi.get_editor_property("collision_profile_name"), "sim", bi.get_editor_property("simulate_physics") if True else "")
            except Exception as e:
                print("  ", b, "ERR", e)

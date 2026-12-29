import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if "Offroad" in a.get_actor_label() or a.get_actor_label() == "BP_Auto_Salzstrasse37":
        m = a.get_component_by_class(unreal.SkeletalMeshComponent)
        print("==", a.get_actor_label(), "collide_with_attached_children", m.get_editor_property("collide_with_attached_children"), "collide_with_environment", m.get_editor_property("collide_with_environment"))
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if c.static_mesh and "Matinee" not in c.static_mesh.get_name():
                print("   ", c.get_name(), c.get_collision_enabled(), c.get_collision_profile_name(), "parent", c.get_attach_parent().get_name())
# physics asset collision disable table
for path in ["/Game/Vehicles/OffroadCar/SKM_Offroad_PhysicsAsset", "/Game/Vehicles/SportsCar/PA_SportsCar"]:
    pa = unreal.load_asset(path)
    print(path, pa.get_constraints(False).__len__() if hasattr(pa,'get_constraints') else '')
    try:
        print("  props", pa.get_editor_property("collision_disable_table"))
    except Exception as e:
        print("  no table prop", e)

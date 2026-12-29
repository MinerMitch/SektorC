import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if "Offroad" in a.get_actor_label():
        m = a.get_component_by_class(unreal.SkeletalMeshComponent)
        for b in ["OffroadCar", "PhysWheel_FL", "PhysWheel_FR", "PhysWheel_BL", "PhysWheel_BR", "VisWheel_FL", "VisWheel_BR", "Root"]:
            try:
                t = m.get_socket_transform(b, unreal.RelativeTransformSpace.RTS_COMPONENT)
                print(b, t.translation, t.rotation.rotator())
            except Exception as e:
                print(b, e)
        # physics body collision enabled per bone?
        for b in ["OffroadCar", "PhysWheel_FL"]:
            try:
                print(b, "collision", m.get_collision_enabled())
            except Exception as e: pass
        try:
            print("bodies", m.get_num_bones())
        except Exception as e: print(e)

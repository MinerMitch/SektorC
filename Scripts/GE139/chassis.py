import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a and a.get_actor_label()=="BP_VehicleAdvOffroadCar_Sachsenring":
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if c.get_name()=="Chassis":
                c.set_collision_profile_name("NoCollision")
                c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
                print("chassis", c.get_collision_enabled(), c.get_collision_profile_name())
print("SAVE", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))

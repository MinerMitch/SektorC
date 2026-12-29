import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a and isinstance(a, unreal.WheeledVehiclePawn):
        print("==", a.get_actor_label(), a.get_class().get_name())
        for c in a.get_components_by_class(unreal.ActorComponent):
            extra = ""
            if isinstance(c, unreal.PrimitiveComponent):
                extra = " coll=%s prof=%s sim=%s" % (c.get_collision_enabled(), c.get_collision_profile_name(), c.is_simulating_physics())
            if isinstance(c, unreal.SkeletalMeshComponent):
                extra += " rel=%s scale=%s" % (c.get_editor_property("relative_location"), c.get_editor_property("relative_scale3d"))
            print("  ", c.get_name(), c.get_class().get_name(), extra)
        mv = a.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
        if mv:
            for prop in ["mass", "chassis_width", "chassis_height", "drag_coefficient", "downforce_coefficient", "center_of_mass_override", "enable_center_of_mass_override"]:
                try:
                    print("   mv", prop, mv.get_editor_property(prop))
                except Exception as e:
                    print("   mv", prop, e)

import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
gw = ues.get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.WheeledVehiclePawn):
    print("=====", a.get_actor_label(), a.get_actor_location(), a.get_actor_rotation())
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        extra = ""
        if isinstance(c, unreal.MeshComponent):
            extra = " mats=" + str([(c.get_material(i).get_name() if c.get_material(i) else None) for i in range(c.get_num_materials())])
        sim = c.is_simulating_physics() if hasattr(c, "is_simulating_physics") else None
        vel = c.get_physics_linear_velocity() if sim else ""
        print("  ", c.get_name(), "vis", c.is_visible(), "hig", c.get_editor_property("hidden_in_game"), "coll", c.get_collision_enabled(), "prof", c.get_collision_profile_name(), "sim", sim, "vel", vel, "grav", c.is_gravity_enabled() if sim else "", "loc", c.get_world_location(), extra)
    mv = a.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
    if mv:
        print("  movement", mv, "gravity?", )
        for p in ["enable_mechanical_sim", "mass"]:
            try: print("   ", p, mv.get_editor_property(p))
            except Exception as e: print("   ", p, e)
    ov = a.get_overlapping_actors()
    print("  overlapping", [(o.get_actor_label(), o.get_class().get_name()) for o in ov])

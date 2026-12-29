import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
gw = ues.get_game_world()
print("pie", gw is not None)
w = gw or ues.get_editor_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    print("=====", a.get_actor_label(), a.get_actor_location())
    mv = a.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
    ws = mv.get_editor_property("wheel_setups")
    for i, s in enumerate(ws):
        wc = s.get_editor_property("wheel_class")
        print("  wheel", i, wc.get_name() if wc else None, s.get_editor_property("bone_name"), s.get_editor_property("additional_offset"))
        if wc:
            cdo = unreal.get_default_object(wc)
            vals = {}
            for p in ["wheel_radius","wheel_width","suspension_max_raise","suspension_max_drop","suspension_damping_ratio","spring_rate","spring_preload","suspension_smoothing","suspension_axis","max_steer_angle","wheel_mass","collision_mesh"]:
                try: vals[p] = cdo.get_editor_property(p)
                except Exception as e: vals[p] = "?"
            print("     ", vals)
    for p in ["mass","drag_coefficient","downforce_coefficient","center_of_mass_override","enable_center_of_mass_override","inertia_tensor_scale","sleep_threshold","suspension_trace_type"]:
        try: print("  mv", p, mv.get_editor_property(p))
        except Exception as e: print("  mv", p, "?")
    m = a.get_component_by_class(unreal.SkeletalMeshComponent)
    for p in ["mass_scale","linear_damping","angular_damping","enable_gravity","override_mass","mass_in_kg"]:
        try:
            bi = m.get_editor_property("body_instance")
            print("  body", p, bi.get_editor_property(p))
        except Exception as e:
            print("  body", p, "?")
    print("  gravity scale?", )
    try: print("  mesh collision profile", m.get_collision_profile_name(), "objtype", m.get_collision_object_type())
    except Exception as e: print(e)

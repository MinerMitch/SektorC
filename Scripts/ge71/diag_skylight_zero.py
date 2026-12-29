import unreal

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()

for a in actors:
    cls = a.get_class().get_name()
    lbl = a.get_actor_label()
    if cls == "SkyLight":
        c = a.light_component
        print("SKYLIGHT ACTOR:", lbl)
        print("  hidden_in_game:", a.get_editor_property("hidden"))
        print("  comp.visible:", c.get_editor_property("visible"))
        print("  comp.hidden_in_game:", c.get_editor_property("hidden_in_game"))
        print("  comp.is_visible():", c.is_visible())
        print("  affects_world:", c.get_editor_property("affects_world"))
        print("  intensity:", c.intensity)
        print("  real_time_capture:", c.real_time_capture)
        print("  cast_shadows:", c.cast_shadows)
        print("  min_occlusion:", c.min_occlusion)
        print("  occlusion_exponent:", c.occlusion_exponent)
        print("  occlusion_combine_mode:", c.occlusion_combine_mode)
    # Check for huge meshes or snow zones that might block sky/DFAO
    if any(k in lbl.lower() for k in ["schneefall", "snow", "vfx", "sky", "dome", "sphere", "cloud", "landscape"]):
        b_orig, b_ext = a.get_actor_bounds(False)
        if b_ext.x > 1000 or b_ext.y > 1000 or b_ext.z > 500:
            print(f"LARGE ACTOR: {lbl} ({cls}) bounds_ext=({b_ext.x:.0f},{b_ext.y:.0f},{b_ext.z:.0f}) hidden={a.is_hidden_ed()}")
            for mc in a.get_components_by_class(unreal.PrimitiveComponent):
                if mc.is_visible():
                    print(f"  comp {mc.get_name()}: cast_shadow={mc.cast_shadow} affect_df={mc.get_editor_property('affect_distance_field_lighting')} affect_indirect={mc.get_editor_property('affect_dynamic_indirect_lighting')}")

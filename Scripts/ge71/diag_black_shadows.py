import unreal

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()

for a in actors:
    cls = a.get_class().get_name()
    lbl = a.get_actor_label()
    if cls in ("SkyLight", "DirectionalLight", "SkyAtmosphere", "VolumetricCloud", "ExponentialHeightFog") or "sky" in lbl.lower() or "dome" in lbl.lower():
        if "laterne" in lbl.lower() or "ampel" in lbl.lower():
            continue
        print(f"=== {lbl} ({cls}) hidden={a.is_hidden_ed()} loc={a.get_actor_location()} ===")
        if cls == "SkyLight":
            c = a.light_component
            for p in ["mobility", "visibility", "affects_world", "intensity", "indirect_lighting_intensity", "real_time_capture", "source_type", "sky_distance_threshold", "lower_hemisphere_is_black", "lower_hemisphere_color", "cast_shadows", "cast_dynamic_shadows", "cubemap", "min_occlusion", "occlusion_max_distance", "occlusion_tint", "cloud_ambient_occlusion", "cloud_ambient_occlusion_strength"]:
                if hasattr(c, p):
                    print(f"  {p} = {getattr(c, p)}")
        elif cls == "DirectionalLight":
            c = a.light_component
            for p in ["mobility", "visibility", "affects_world", "intensity", "indirect_lighting_intensity", "atmosphere_sun_light", "atmosphere_sun_light_index", "cast_shadows", "cast_dynamic_shadows", "cast_cloud_shadows", "cloud_shadow_strength"]:
                if hasattr(c, p):
                    print(f"  {p} = {getattr(c, p)}")
        elif cls == "VolumetricCloud":
            c = a.get_component_by_class(unreal.VolumetricCloudComponent)
            if c:
                for p in ["visibility", "layer_bottom_altitude", "layer_height", "material"]:
                    if hasattr(c, p):
                        print(f"  {p} = {getattr(c, p)}")
        elif cls == "SkyAtmosphere":
            c = a.get_component_by_class(unreal.SkyAtmosphereComponent)
            if c:
                for p in ["visibility", "transform_mode", "multi_scattering_factor", "rayleigh_scattering_scale", "mie_scattering_scale", "sky_luminance_factor"]:
                    if hasattr(c, p):
                        print(f"  {p} = {getattr(c, p)}")

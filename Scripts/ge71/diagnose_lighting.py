import unreal

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world() or ues.get_editor_world()
print("WORLD:", w)
actors = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
print("TOTAL ACTORS:", len(actors))

for a in actors:
    cls = a.get_class().get_name()
    lbl = a.get_actor_label()
    if any(k in cls.lower() for k in ["light", "sky", "fog", "postprocess", "daynight", "atmosphere", "cloud"]) or any(k in lbl.lower() for k in ["sonne", "skylight", "postprocess", "daynight", "fog", "ppv"]):
        if any(skip in lbl.lower() for skip in ["ampel", "laterne", "lampe", "schneewall", "mauer", "auto", "kamera", "informant", "faehrte"]):
            continue
        print(f"ACTOR: {lbl} ({cls})")
        if cls == "DirectionalLight":
            c = a.light_component
            print(f"  rot={a.get_actor_rotation()} intensity={c.intensity} color={c.light_color} temp={c.temperature} use_temp={c.use_temperature} indirect={c.indirect_lighting_intensity} atm_sun={c.atmosphere_sun_light}")
        elif cls == "SkyLight":
            c = a.light_component
            print(f"  intensity={c.intensity} color={c.light_color} indirect={c.indirect_lighting_intensity} realtime={c.real_time_capture} lower_black={c.lower_hemisphere_is_black} lower_color={c.lower_hemisphere_color} source={c.source_type}")
        elif cls == "SkyAtmosphere":
            c = a.get_component_by_class(unreal.SkyAtmosphereComponent)
            if c:
                print(f"  rayleigh_scale={c.rayleigh_scattering_scale} mie_scale={c.mie_scattering_scale} multi_scatter={c.multi_scattering_factor} ground_albedo={c.ground_albedo}")
        elif cls == "ExponentialHeightFog":
            c = a.component
            print(f"  density={c.fog_density} max_opacity={c.fog_max_opacity} start_dist={c.start_distance} color={c.fog_inscattering_color} height_falloff={c.fog_height_falloff} volumetric={c.enable_volumetric_fog}")
        elif cls == "PostProcessVolume":
            s = a.settings
            print(f"  unbound={a.unbound} enabled={a.enabled} priority={a.priority} blend_weight={a.blend_weight}")
            for prop in dir(s):
                if prop.startswith("override_"):
                    try:
                        if getattr(s, prop):
                            base = prop[len("override_"):]
                            bval = getattr(s, base) if hasattr(s, base) else "?"
                            print(f"    {base} = {bval}")
                    except Exception:
                        pass
        elif "DayNight" in cls:
            for p in ["time_of_day_hours", "day_of_year", "latitude_deg", "max_sun_intensity", "max_sky_intensity", "min_sky_intensity", "sun_intensity", "sky_light_intensity"]:
                if hasattr(a, p):
                    print(f"  {p} = {getattr(a, p)}")

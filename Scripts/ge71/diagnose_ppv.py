import unreal

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world() or ues.get_editor_world()
actors = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)

for a in actors:
    cls = a.get_class().get_name()
    lbl = a.get_actor_label()
    if any(k in cls.lower() for k in ["fog", "postprocess", "daynight", "cloud"]) or any(k in lbl.lower() for k in ["postprocess", "daynight", "fog", "ppv"]):
        if any(skip in lbl.lower() for skip in ["ampel", "laterne", "lampe", "schneewall", "mauer", "auto", "kamera", "informant", "faehrte"]):
            continue
        print(f"ACTOR: {lbl} ({cls})")
        if cls == "ExponentialHeightFog":
            c = a.component
            print(f"  density={c.fog_density} max_opacity={c.fog_max_opacity} start_dist={c.start_distance} height_falloff={c.fog_height_falloff} volumetric={c.enable_volumetric_fog} color={c.fog_inscattering_luminance}")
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
            for p in dir(a):
                if not p.startswith("_") and any(k in p.lower() for k in ["time", "hour", "day", "sun", "sky", "night", "start"]):
                    try:
                        v = getattr(a, p)
                        if not callable(v):
                            print(f"  {p} = {v}")
                    except Exception:
                        pass

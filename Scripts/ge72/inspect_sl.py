
import unreal

sys_lw = unreal.load_asset("/Niagara/DefaultAssets/Templates/Systems/FountainLightweight")
em = sys_lw.get_editor_property("emitter_handles")[0].get_editor_property("stateless_emitter")

print("=== STATELESS EMITTER EXPORT_TEXT (first 4000 chars) ===")
# Check all properties via export_text on modules or iterating known names
for p in [
    "b_deterministic", "random_seed", "fixed_bounds", "emitter_state",
    "spawn_infos", "modules", "renderers", "platforms", "scalability_overrides",
    "b_local_space", "local_space", "sim_target", "b_can_be_disabled_by_scalability"
]:
    try:
        v = em.get_editor_property(p)
        print(f"  em.{p} = {v}")
    except Exception:
        pass

print("\n=== SPAWN INFOS ===")
for si in em.get_editor_property("spawn_infos"):
    print("  SpawnInfo:", si.export_text())

print("\n=== EMITTER STATE ===")
print("  EmitterState:", em.get_editor_property("emitter_state").export_text())

print("\n=== RENDERERS ===")
for r in em.get_editor_property("renderers"):
    print("  Renderer:", r, type(r))
    for rp in ["material", "alignment", "facing_mode", "sort_mode", "b_cast_shadows", "cast_shadows", "sub_image_size", "pivot_in_uv_space"]:
        try:
            print(f"    r.{rp} = {r.get_editor_property(rp)}")
        except Exception:
            pass

print("\n=== KEY MODULES ===")
key_mods = [
    "InitializeParticle", "ShapeLocation", "AddVelocity",
    "AccelerationForce", "CurlNoiseForce", "Drag", "GravityForce",
    "ScaleColor", "ScaleSpriteSize", "SpriteRotationRate"
]
for m in em.get_editor_property("modules"):
    cname = m.get_class().get_name()
    if any(k in cname for k in key_mods):
        print(f"\n  [{cname}] enabled={m.get_editor_property('b_module_enabled') if hasattr(m, 'b_module_enabled') else '?'}")
        for prop_try in [
            "b_module_enabled", "module_enabled",
            "lifetime_distribution", "color_distribution", "mass_distribution", "sprite_size_distribution", "sprite_rotation_distribution",
            "b_set_lifetime", "b_set_color", "b_set_mass", "b_set_sprite_size", "b_set_sprite_rotation",
            "shape_primitive", "box_size", "box_surface_only", "shape_location_offset",
            "velocity_type", "linear_velocity_distribution", "cone_velocity_distribution", "cone_axis", "cone_angle",
            "acceleration_distribution", "coordinate_space",
            "noise_strength", "noise_frequency", "noise_amplitude",
            "drag_distribution",
            "gravity_distribution",
            "scale_distribution", "b_scale_alpha",
            "rotation_rate_distribution",
        ]:
            try:
                v = m.get_editor_property(prop_try)
                s = v.export_text() if hasattr(v, "export_text") else str(v)
                print(f"    {prop_try} = {s[:180]}")
            except Exception:
                pass


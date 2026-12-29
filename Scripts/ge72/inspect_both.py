
import unreal

sys_lw = unreal.load_asset("/Niagara/DefaultAssets/Templates/Systems/FountainLightweight")
em = sys_lw.get_editor_property("emitter_handles")[0].get_editor_property("stateless_emitter")

print("=== STATELESS RENDERER PROPS ===")
for pname in ["renderer_properties", "renderers", "b_local_space", "local_space", "b_deterministic", "fixed_bounds", "emitter_template_class", "bounds_mode", "calculate_bounds_mode"]:
    try:
        print(f"  em.{pname} = {em.get_editor_property(pname)}")
    except Exception:
        pass

print("\n=== STATELESS MODULES FULL PROPERTY DUMP (key modules) ===")
key_mods = ["InitializeParticle", "ShapeLocation", "AddVelocity", "AccelerationForce", "CurlNoiseForce", "Drag", "GravityForce", "ScaleColor", "ScaleSpriteSize", "SpriteRotationRate"]
for m in em.get_editor_property("modules"):
    cname = m.get_class().get_name()
    if any(k in cname for k in key_mods):
        # Use unreal.EditorAssetLibrary / subobject export or dir
        print(f"\n--- {cname} ---")
        for p in [
            "b_module_enabled", "module_enabled", "is_module_enabled",
            "lifetime_distribution", "color_distribution", "mass_distribution", "sprite_size_distribution", "sprite_rotation_distribution",
            "b_set_lifetime", "b_set_color", "b_set_mass", "b_set_sprite_size", "b_set_sprite_rotation",
            "shape_primitive", "box_size", "box_surface_only", "box_surface_expansion",
            "velocity_type", "linear_velocity_distribution", "cone_velocity_distribution", "cone_axis", "cone_angle",
            "acceleration_distribution", "coordinate_space",
            "noise_strength", "noise_frequency", "noise_amplitude",
            "drag_distribution", "gravity_distribution",
            "scale_distribution", "scale_alpha",
            "rotation_rate_distribution",
        ]:
            try:
                v = m.get_editor_property(p)
                s = v.export_text() if hasattr(v, "export_text") else str(v)
                print(f"  {p} = {s[:160]}")
            except Exception:
                pass

print("\n=== CHECK STANDARD NiagaraSystem (/Niagara/DefaultAssets/DefaultSystem) ===")
sys_std = unreal.load_asset("/Niagara/DefaultAssets/DefaultSystem")
print("Standard emitter_handles:", sys_std.get_editor_property("emitter_handles"))
# Check if NiagaraPythonEmitter works on HangingParticulates
em_hp = unreal.load_asset("/Niagara/DefaultAssets/Templates/Emitters/HangingParticulates")
print("HangingParticulates local_space:", em_hp.get_editor_property("local_space"))
print("HangingParticulates sim_target:", em_hp.get_editor_property("sim_target") if hasattr(em_hp, "sim_target") else "try get_editor_property")
for p in ["local_space", "sim_target", "fixed_bounds", "calculate_bounds_mode", "renderers", "renderer_properties"]:
    try:
        print(f"  HP.{p} = {em_hp.get_editor_property(p)}")
    except Exception as e:
        print(f"  HP.{p} err: {e}")


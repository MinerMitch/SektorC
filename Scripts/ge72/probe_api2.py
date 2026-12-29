
import unreal

print("=== ALL NiagaraExt / NiagaraToolset / NiagaraEditor classes ===")
for name in sorted(dir(unreal)):
    if any(k in name for k in ["NiagaraExt", "NiagaraToolset", "NiagaraSystem", "NiagaraEmitter", "NiagaraSpriteRenderer"]):
        if "MovieScene" in name or "Section" in name or "Track" in name:
            continue
        cls = getattr(unreal, name)
        props = []
        if hasattr(cls, "static_class"):
            pass
        methods = [m for m in dir(cls) if not m.startswith("_") and callable(getattr(cls, m, None))]
        std = {"cast","get_class","get_default_object","get_editor_property","get_editor_property_names","get_fname","get_full_name","get_name","get_outer","get_outermost","get_package","get_path_name","get_typed_outer","get_world","is_package_external","modify","rename","set_editor_properties","set_editor_property","static_class","call_method","acquire_editor_element_handle","edit_property","is_editor_property_overridden","modify_property","reset_editor_property","assign","copy","export_text","import_text","static_struct","to_dict","to_tuple","get_display_name","static_enum"}
        own = [m for m in methods if m not in std]
        if own:
            print(f"  {name}: {own}")

print("\n=== INSPECT HangingParticulates & BlowingParticles & FountainLightweight ===")
for p in [
    "/Niagara/DefaultAssets/Templates/Emitters/HangingParticulates",
    "/Niagara/DefaultAssets/Templates/Emitters/BlowingParticles",
    "/Niagara/DefaultAssets/Templates/Systems/FountainLightweight",
    "/Niagara/DefaultAssets/DefaultSystem",
]:
    asset = unreal.load_asset(p)
    print(f"Asset {p}: {type(asset)}")
    if asset:
        for prop in ["warmup_time", "warmup_tick_count", "warmup_tick_delta", "fixed_bounds", "b_fixed_bounds", "emitter_handles"]:
            try:
                v = asset.get_editor_property(prop)
                print(f"  prop {prop} = {v}")
            except Exception:
                pass
        # Check NiagaraFunctionLibrary.get_all_emitters or similar
        if isinstance(asset, unreal.NiagaraSystem):
            try:
                ems = unreal.NiagaraFunctionLibrary.get_all_emitters(asset)
                print("  get_all_emitters:", ems)
            except Exception as e:
                print("  get_all_emitters err:", e)


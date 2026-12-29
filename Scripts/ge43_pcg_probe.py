import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = eas.get_all_level_actors()
print("=== ALL 47 ACTORS ===")
for a in actors:
    print(f"  [{a.get_folder_path()}] {a.get_actor_label()} ({a.get_class().get_name()})")

# Inspect PCG node properties by instantiating temporary settings objects
def dump_props(cls):
    obj = cls()
    names = [n for n in dir(obj) if not n.startswith("_") and not callable(getattr(obj, n, None))]
    # Filter out standard UObject/PCGSettings boilerplate
    skip = {"category", "debug", "debug_settings", "description", "determinism_settings", "enabled", "expose_to_library", "filter_on_tags", "print_shader_debug_values", "seed", "tags_applied_on_output", "use_seed", "break_debugger", "execution_dependency_required", "profile_kernel_index", "hlsl_settings", "gpu_execution"}
    interesting = [n for n in names if n not in skip]
    print(f"\n{cls.__name__}: {interesting}")

for c in [
    unreal.PCGGetLandscapeSettings,
    unreal.PCGSurfaceSamplerSettings,
    unreal.PCGPointFilterSettings,
    unreal.PCGDensityNoiseSettings,
    unreal.PCGDensityFilterSettings,
    unreal.PCGTransformPointsSettings,
    unreal.PCGStaticMeshSpawnerSettings,
    unreal.PCGWorldRaycastElementSettings,
]:
    dump_props(c)

# Check PCGMeshSelectorWeightedEntry / PCGSoftISMComponentDescriptor
e = unreal.PCGMeshSelectorWeightedEntry()
print("\nPCGMeshSelectorWeightedEntry:", [n for n in dir(e) if not n.startswith("_") and not callable(getattr(e, n, None))])
d = e.get_editor_property("descriptor")
print("Descriptor class:", type(d).__name__, [n for n in dir(d) if not n.startswith("_") and not callable(getattr(d, n, None))][:35])

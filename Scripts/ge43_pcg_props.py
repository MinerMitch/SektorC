import unreal

base_dir = set(dir(unreal.PCGSettings))
for c in [
    unreal.PCGGetLandscapeSettings,
    unreal.PCGSurfaceSamplerSettings,
    unreal.PCGPointFilterSettings,
    unreal.PCGDensityNoiseSettings,
    unreal.PCGDensityFilterSettings,
    unreal.PCGTransformPointsSettings,
    unreal.PCGStaticMeshSpawnerSettings,
    unreal.PCGWorldRaycastElementSettings,
    unreal.PCGMeshSelectorWeighted,
    unreal.PCGMeshSelectorWeightedEntry,
]:
    own = sorted([n for n in dir(c) if not n.startswith("_") and n not in base_dir])
    print(f"{c.__name__}: {own}")

e = unreal.PCGMeshSelectorWeightedEntry()
d = e.get_editor_property("descriptor")
print("Descriptor:", type(d).__name__, [n for n in dir(d) if not n.startswith("_") and any(k in n for k in ["mesh", "cull", "collis", "shadow", "affect", "distance", "body"])])
print("PCGPointFilterOperator:", [n for n in dir(unreal.PCGPointFilterOperator) if not n.startswith("_")])

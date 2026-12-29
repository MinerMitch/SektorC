import unreal

# 1. Check materials in /Game/SektorC/Materials
mats = unreal.EditorAssetLibrary.list_assets("/Game/SektorC/Materials", recursive=True, include_folder=False)
print("MATERIALS_IN_SEKTORC:", len(mats))
for m in sorted(mats):
    if any(k in m.lower() for k in ["kies", "schotter", "stein", "sockel", "strasse", "weg", "land", "asphalt"]):
        print(" ", m)

# 2. Check Nanite tessellation cvar existence via console command
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
for cv in ["r.Nanite.AllowTessellation", "r.Nanite.Tessellation"]:
    print(f"STR {cv} = {repr(unreal.SystemLibrary.get_console_variable_string_value(cv))}")

# 3. Inspect PCGGraph methods & key node settings properties
print("\nPCGGraph methods:", [m for m in dir(unreal.PCGGraph) if not m.startswith("_") and any(k in m for k in ["node", "edge", "add", "get", "input", "output", "param"])])
for cls_name in ["PCGGetLandscapeSettings", "PCGSurfaceSamplerSettings", "PCGDensityNoiseSettings", "PCGDensityFilterSettings", "PCGTransformPointsSettings", "PCGStaticMeshSpawnerSettings", "PCGPointFilterSettings", "PCGPointFilterRangeSettings", "PCGWorldRayHitSettings", "PCGProjectionSettings", "PCGDifferenceSettings", "PCGMeshSelectorWeighted", "PCGMeshSelectorWeightedEntry"]:
    cls = getattr(unreal, cls_name, None)
    if cls:
        props = [p for p in dir(cls) if not p.startswith("_")]
        print(f"  {cls_name}: {props[:25]}")

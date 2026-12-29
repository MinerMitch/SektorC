import unreal

ed = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ed.get_editor_world()
print("WORLD:", w.get_path_name() if w else None)

# Check PlayerStart(s) and existing vehicles in level
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()
print("TOTAL_ACTORS:", len(actors))
for a in actors:
    cn = a.get_class().get_name()
    lbl = a.get_actor_label()
    if "PlayerStart" in cn or "Vehicle" in cn or "SportsCar" in cn or "Offroad" in cn or "MetaHuman" in lbl or "Crowd" in cn or "ZoneGraph" in cn:
        loc = a.get_actor_location()
        print(f"  ACTOR: {lbl} ({cn}) @ ({loc.x:.0f}, {loc.y:.0f}, {loc.z:.0f})")

# Check MetaHumanDefaultPipelineType & QualityLevel enums
print("PIPELINE_TYPES:", [x for x in dir(unreal.MetaHumanDefaultPipelineType) if not x.startswith("_")])
print("QUALITY_LEVELS:", [x for x in dir(unreal.MetaHumanQualityLevel) if not x.startswith("_")])

# Check MetaHumanCharacterEditorSubsystem methods
mh_sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
print("MH_SUB_METHODS:", [m for m in dir(mh_sub) if not m.startswith("_") and ("build" in m.lower() or "wardrobe" in m.lower() or "preset" in m.lower() or "body" in m.lower() or "skin" in m.lower() or "face" in m.lower() or "apply" in m.lower() or "random" in m.lower() or "conform" in m.lower() or "commit" in m.lower() or "assemble" in m.lower() or "texture" in m.lower())])

# Check available assets in /MetaHumanCharacter and /MetaHumanCrowd
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for path in ["/MetaHumanCharacter", "/MetaHumanCrowd"]:
    assets = ar.get_assets_by_path(path, recursive=True)
    print(f"ASSETS in {path}: {len(assets)}")
    interesting = [str(a.package_name) for a in assets if any(k in str(a.asset_name) for k in ["Preset", "Wardrobe", "Outfit", "Groom", "Hair", "Pipeline", "Crowd", "SKM_", "BP_"])]
    for it in interesting[:25]:
        print("  ", it)
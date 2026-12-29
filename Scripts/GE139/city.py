import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a and (isinstance(a, unreal.WheeledVehiclePawn) or isinstance(a, unreal.PlayerStart)):
        loc = a.get_actor_location()
        print("%s (%.1f, %.1f, %.1f) yaw %.1f" % (a.get_actor_label(), loc.x, loc.y, loc.z, a.get_actor_rotation().yaw))
print("DIRTY_MAPS", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])

# city sample chassis collision
paths = [
"/Game/CitySampleVehicles/Blueprint/BP_Vehicle",
"/Game/CitySampleVehicles/vehicle01_Van/BP_vehicle01_Van",
"/Game/CitySampleVehicles/vehicle02_Car/BP_vehicle02_Car",
"/Game/CitySampleVehicles/vehicle08_Trailer/BP_trailer01_Truck",
"/Game/CitySampleVehicles/vehicle10_Bus/BP_vehicle10_Bus",
]
for p in paths:
    bp = unreal.EditorAssetLibrary.load_asset(p)
    if not bp:
        print("missing", p); continue
    gc = bp.generated_class()
    cdo = unreal.get_default_object(gc)
    print("==", p, "cdo", cdo.get_class().get_name())
    for c in cdo.get_components_by_class(unreal.PrimitiveComponent):
        print("  ", c.get_name(), c.get_class().get_name(), c.get_collision_enabled(), c.get_collision_profile_name())

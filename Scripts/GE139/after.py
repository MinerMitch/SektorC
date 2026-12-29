import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a and (isinstance(a, unreal.WheeledVehiclePawn) or isinstance(a, unreal.PlayerStart)):
        loc = a.get_actor_location(); rot = a.get_actor_rotation()
        print("%s|%s|(%.1f, %.1f, %.1f)|p%.1f y%.1f r%.1f" % (a.get_actor_label(), a.get_class().get_name(), loc.x, loc.y, loc.z, rot.pitch, rot.yaw, rot.roll))
p = "/Game/VehicleTemplate/Blueprints/OffroadCar/BP_VehicleAdvOffroadCar"
print("exists", unreal.EditorAssetLibrary.does_asset_exist(p))

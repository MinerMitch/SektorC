import unreal
p = "/Game/VehicleTemplate/Blueprints/OffroadCar/BP_VehicleAdvOffroadCar"
print("exists", unreal.EditorAssetLibrary.does_asset_exist(p))
bp = unreal.EditorAssetLibrary.load_asset(p)
print("bp", bp)
try:
    gc = unreal.EditorAssetLibrary.load_blueprint_class(p)
    print("gc", gc)
except Exception as e:
    print("gc err", e)
try:
    gen = bp.generated_class()
    print("gen", gen)
except Exception as e:
    print("gen err", e)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    print("LIVE", a.get_actor_label(), a.get_class().get_name(), a.get_actor_location())

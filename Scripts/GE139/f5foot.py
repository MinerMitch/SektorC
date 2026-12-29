import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
print("controlled", pawn.get_actor_label(), pawn.get_class().get_name())
# move next to extra offroad
cars = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn)}
extra = cars.get("BP_Offroad_Salzstrasse37_Vorlage")
print("extra", extra.get_actor_location() if extra else None)
if extra and isinstance(pawn, unreal.Character):
    loc = extra.get_actor_location()
    pawn.set_actor_location(unreal.Vector(loc.x - 250, loc.y + 180, loc.z + 100), False, True)
pc.reset_player_vehicle()
print("reset done")
if extra:
    print("extra after", extra.get_actor_location(), extra.get_actor_rotation())

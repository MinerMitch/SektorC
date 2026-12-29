import unreal

gw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(gw, 0)
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
car = None
for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.WheeledVehiclePawn):
    if a.get_actor_label() == "BP_Auto_Salzstrasse37":
        car = a
        break
if not car or not pawn:
    print("MISSING", bool(car), bool(pawn))
    raise SystemExit(1)

cl = car.get_actor_location()
# Neben das Auto stellen, innerhalb VehicleEnterRadius 500
target = unreal.Vector(cl.x - 220.0, cl.y + 40.0, cl.z + 90.0)
pawn.set_actor_location(target, False, True)
pawn.set_actor_rotation(unreal.Rotator(0.0, car.get_actor_rotation().yaw, 0.0), False)
print("APPROACHED", pawn.get_actor_location(), "CAR", cl)
print("DRIVING", pc.is_driving_vehicle())

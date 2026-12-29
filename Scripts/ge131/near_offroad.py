import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=unreal.GameplayStatics.get_player_pawn(w,0)
car=[a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn) if a.get_actor_label()=='BP_SektorC_Offroad_Salzstrasse37'][0]
c=car.get_actor_location()
pawn.set_actor_location(unreal.Vector(c.x-150.0, c.y-260.0, c.z+110.0), False, True)
print('player placed near offroad', car.get_actor_location())

import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pawn=unreal.GameplayStatics.get_player_pawn(w,0)
car=[a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn) if a.get_actor_label()=='BP_Auto_Salzstrasse37'][0]
c=car.get_actor_location()
pawn.set_actor_location(unreal.Vector(c.x-250.0, c.y-200.0, c.z+100.0), False, True)
print('placed', pawn.get_class().get_name())

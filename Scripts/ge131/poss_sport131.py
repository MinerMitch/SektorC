import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    if a.get_actor_label()=="BP_Auto_Salzstrasse37": pc.possess(a)
print("controlled", pc.get_controlled_pawn().get_actor_label(), pc.get_controlled_pawn().get_actor_location())

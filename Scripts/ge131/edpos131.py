import unreal
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); print("pie", les.is_in_play_in_editor())
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    l=a.get_actor_label()
    if l in ("BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37","SC_PlayerStart_Salzstrasse37"): print(l, a.get_actor_location(), a.get_actor_rotation())

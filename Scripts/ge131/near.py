import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=unreal.GameplayStatics.get_player_pawn(w,0)
p=pawn.get_actor_location()
print('pawn', p, 'ctrl', pc.get_control_rotation())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn):
    l=a.get_actor_location()
    d=math.hypot(l.x-p.x, l.y-p.y)
    if d<2500:
        print(round(d), a.get_actor_label(), a.get_class().get_name(), (round(l.x),round(l.y),round(l.z)))
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
    l=a.get_actor_location()
    d=math.hypot(l.x-p.x, l.y-p.y)
    if d<1200:
        print('sm', round(d), a.get_actor_label(), (round(l.x),round(l.y),round(l.z)))

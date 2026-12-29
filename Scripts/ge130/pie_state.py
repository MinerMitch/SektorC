import unreal
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
print('pie', les.is_in_play_in_editor())
w=ues.get_game_world()
print('game world', w)
if w:
    pc=unreal.GameplayStatics.get_player_controller(w,0)
    pawn=unreal.GameplayStatics.get_player_pawn(w,0)
    print('pc', pc.get_class().get_name() if pc else None, 'pawn', pawn.get_actor_label() if pawn else None, pawn.get_class().get_name() if pawn else None, pawn.get_actor_location() if pawn else None, pawn.get_actor_rotation() if pawn else None)
    print('has reset', hasattr(pc,'reset_player_vehicle'))
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
        cn=a.get_class().get_name()
        if 'Traffic' in cn: continue
        r=a.get_actor_rotation()
        print('veh', a.get_actor_label(), cn, a.get_actor_location(), (round(r.pitch,1),round(r.yaw,1),round(r.roll,1)))

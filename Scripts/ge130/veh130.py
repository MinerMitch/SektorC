import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
print('gm', w.get_world_settings().get_editor_property('default_game_mode'))
for a in eas.get_all_level_actors():
    cn=a.get_class().get_name()
    if isinstance(a, unreal.WheeledVehiclePawn) or 'Vehicle' in cn or 'Auto' in cn or 'Offroad' in cn or 'Car' in cn:
        l=a.get_actor_location(); r=a.get_actor_rotation()
        o,e=a.get_actor_bounds(False)
        print(a.get_actor_label(), cn, (round(l.x),round(l.y),round(l.z)), (round(r.pitch,1),round(r.yaw,1),round(r.roll,1)), 'boundsO',(round(o.x),round(o.y),round(o.z)),'ext',(round(e.x),round(e.y),round(e.z)))
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.PlayerStart):
        l=a.get_actor_location(); print('PS', a.get_actor_label(), (round(l.x),round(l.y),round(l.z)), round(a.get_actor_rotation().yaw,1))

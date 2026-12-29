import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
print('pie', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
for a in eas.get_all_level_actors():
    l=a.get_actor_location()
    if -21500<l.x<-13000 and -9500<l.y<-2500:
        lab=a.get_actor_label()
        if lab.startswith('SM_Salz_GE111_Hedge') : continue
        o,e=a.get_actor_bounds(False)
        print('A', lab, a.get_class().get_name(), round(l.x), round(l.y), round(l.z), 'ext', round(e.x), round(e.y), round(e.z))

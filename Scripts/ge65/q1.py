import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("MAP",w.get_path_name())
for a in eas.get_all_level_actors():
    f=str(a.get_folder_path())
    if 'Schneefall' in f or 'Snow' in a.get_actor_label():
        comps=a.get_components_by_class(unreal.ActorComponent)
        info=[]
        for c in comps:
            s=c.get_class().get_name()
            if isinstance(c,unreal.NiagaraComponent): s+=":"+str(c.get_asset().get_path_name() if c.get_asset() else None)
            if isinstance(c,unreal.ParticleSystemComponent): s+=":"+str(c.template.get_path_name() if c.template else None)
            info.append(s)
        print(a.get_actor_label(),a.get_class().get_name(),f,a.get_actor_location(),a.get_actor_scale3d(),a.tags,info)

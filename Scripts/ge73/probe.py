
import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("WORLD",w.get_path_name())
acts=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
print("N",len(acts))
for a in acts:
    c=a.get_class().get_name()
    if any(k in c for k in ["Vehicle","SnowTrack","PlayerStart"]): print(c,a.get_actor_label(),a.get_actor_location())


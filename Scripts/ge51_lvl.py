
import unreal, json
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
es = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = ues.get_editor_world()
actors = es.get_all_level_actors()
print("WORLD:", w.get_name() if w else None, "PATH:", w.get_path_name() if w else None, "ACTORS:", len(actors))

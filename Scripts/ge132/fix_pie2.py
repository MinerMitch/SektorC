s = open("D:/SektorC/Scripts/ge132/pie_shots.py", "r", encoding="utf-8").read()
old = 'cap = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))'
new = 'cap = unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(gw, unreal.SceneCapture2D, unreal.Transform())\nunreal.GameplayStatics.finish_spawning_actor(cap, unreal.Transform())'
assert old in s, "old spawn not found"
s = s.replace(old, new)
s = s.replace('unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(cap)', 'cap.destroy_actor()')
open("D:/SektorC/Scripts/ge132/pie_shots.py", "w", encoding="utf-8").write(s)
print("PATCHED pie_shots.py for gw spawn")

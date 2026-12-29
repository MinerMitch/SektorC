s = open("D:/SektorC/Scripts/ge132/pie_shots.py", "r", encoding="utf-8").read()
old = """cap = unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(gw, unreal.SceneCapture2D, unreal.Transform())
unreal.GameplayStatics.finish_spawning_actor(cap, unreal.Transform())"""
new = """cap = next(a for a in all_acts if a.get_actor_label() == "GE132_TempPieCam")"""
assert old in s, "old not found"
s = s.replace(old, new)
s = s.replace("cap.destroy_actor()", "print('CAM_DONE')")
open("D:/SektorC/Scripts/ge132/pie_shots.py", "w", encoding="utf-8").write(s)
print("PATCHED pie_shots.py")

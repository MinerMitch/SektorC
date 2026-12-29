import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = ues.get_editor_world()
print("WORLD", w.get_path_name())
print("IN_PIE", les.is_in_play_in_editor())
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = [a for a in eas.get_all_level_actors() if a]
print("ACTORS", len(acts))
from collections import Counter
cnt = Counter()
for a in acts:
    cn = a.get_class().get_name()
    lab = a.get_actor_label()
    if isinstance(a, unreal.PlayerStart) or isinstance(a, unreal.WheeledVehiclePawn) or "Traffic" in cn or "Traffic" in lab or "Crowd" in cn or "Pedestrian" in cn or "Spawner" in cn or "Spawner" in lab or "Vehicle" in cn or "Mass" in cn or "ZoneGraph" in cn:
        loc = a.get_actor_location(); rot = a.get_actor_rotation()
        print("A|%s|%s|(%.1f, %.1f, %.1f)|p=%.1f y=%.1f r=%.1f|hidden=%s|lvl=%s" % (lab, cn, loc.x, loc.y, loc.z, rot.pitch, rot.yaw, rot.roll, a.is_hidden_ed() if hasattr(a,'is_hidden_ed') else '?', a.get_level().get_outer().get_name()))
    cnt[cn]+=1
print("DIRTY_MAPS", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print("DIRTY_CONTENT", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
for k,v in sorted(cnt.items()):
    if any(s in k for s in ("Traffic","Crowd","Pedestrian","Vehicle","Spawner","Mass")):
        print("CNT", k, v)

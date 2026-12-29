import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
from collections import Counter
c = Counter()
for a in eas.get_all_level_actors():
    if a is None: continue
    if isinstance(a, unreal.Pawn):
        loc = a.get_actor_location()
        print("PAWN|%s|%s|%s|%.1f|%.1f|%.1f|yaw=%.1f" % (a.get_actor_label(), a.get_class().get_name(), a.get_class().get_path_name(), loc.x, loc.y, loc.z, a.get_actor_rotation().yaw))
    c[a.get_class().get_name()] += 1
print("CLASSES", sorted(c.items()))

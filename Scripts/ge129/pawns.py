import unreal
from collections import Counter
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
c = Counter()
for a in eas.get_all_level_actors():
    cn = a.get_class().get_name()
    if isinstance(a, unreal.Pawn) or "Vehicle" in cn or "Car" in cn or "Auto" in cn:
        c[cn] += 1
        if not cn.startswith("BP_AAA_TrafficVehicle"):
            print(cn, a.get_actor_label(), a.get_actor_location())
print(c)

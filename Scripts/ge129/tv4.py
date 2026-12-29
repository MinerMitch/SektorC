
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
a=acts["GE127_TrafficVeh_05"]
print([n for n in dir(a) if not n.startswith("_")])
for c in a.get_components_by_class(unreal.ActorComponent):
    print("COMP", c.get_name(), c.get_class().get_name())
la=acts["GE129_Lane_B95_out"]
print("LANE", la.get_class().get_name(), [n for n in dir(la) if not n.startswith("_") and not hasattr(unreal.Actor, n)])

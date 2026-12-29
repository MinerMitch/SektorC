import unreal
from collections import Counter
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cc=Counter(); pc=Counter()
for a in eas.get_all_level_actors():
    cc[a.get_class().get_name()]+=1
    for c in a.get_components_by_class(unreal.ActorComponent):
        pc[c.get_class().get_name()]+=1
print(cc.most_common())
print(pc.most_common())
for a in eas.get_all_level_actors():
    cn=a.get_class().get_name()
    if cn not in ("StaticMeshActor","Actor") and not cn.startswith("HISM"):
        l=a.get_actor_location()
        if -210000<l.x<-55000 and -110000<l.y<-15000 or cn in ("DecalActor",):
            print("ACT", a.get_actor_label(), cn, round(l.x), round(l.y), round(l.z), a.is_hidden_ed())


import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if "GE137" in lab or "Preview" in lab:
        P("ACTOR", lab, a.get_class().get_name(), a.get_actor_location())
pkgs = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
P("DIRTY_MAPS", [p.get_name() for p in pkgs])
cp = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
P("DIRTY_CONTENT", [p.get_name() for p in cp])
open(r"D:\SektorC\Scripts\ge137\dirty2.txt","w",encoding="utf-8").write("\n".join(OUT))

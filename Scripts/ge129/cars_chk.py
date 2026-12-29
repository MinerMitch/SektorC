
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ("BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37"):
        print(a.get_actor_label(), a.get_actor_location(), a.get_actor_rotation())
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if isinstance(c, unreal.MeshComponent):
                print("   ", c.get_name(), c.get_class().get_name(), c.get_collision_enabled())

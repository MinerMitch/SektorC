
import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("world", ues.get_editor_world().get_name(), "pie", les.is_in_play_in_editor())
print("dirty maps", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print("dirty content", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if lab in ("BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37") or lab.startswith("SM_Gelaende"):
        l=a.get_actor_location()
        extra=""
        if lab.startswith("SM_Gelaende"):
            c=a.get_component_by_class(unreal.StaticMeshComponent); extra=c.static_mesh.get_path_name()
        print(lab, round(l.x), round(l.y), round(l.z), round(a.get_actor_rotation().yaw), extra)
    if lab in ("BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37"):
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.get_collision_enabled()!=unreal.CollisionEnabled.NO_COLLISION and ("Body" in c.get_name() or "Chas" in c.get_name()):
                print("   coll", c.get_name(), c.get_collision_enabled())


import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
print([m for m in dir(eas) if 'dup' in m or 'spawn' in m])
a=[a for a in eas.get_all_level_actors() if a.get_actor_label()=="GE127_Lane_Salzstrasse_NE"][0]
sp=a.get_component_by_class(unreal.SplineComponent)
print([m for m in dir(sp) if 'point' in m or 'closed' in m or 'spline_type' in m])
print(a.get_folder_path(), sp.get_spline_point_type(0))

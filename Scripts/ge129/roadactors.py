
import unreal, json, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
roads = []
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if any(k in lab for k in ["Road", "Strass", "Asphalt", "A72", "A4_", "Autobahn", "B95", "Bridge", "Bruecke", "Kreuz", "Ramp"]):
        o, e = a.get_actor_bounds(False)
        roads.append((lab, round(o.x), round(o.y), round(o.z), round(e.x), round(e.y), round(e.z)))
for r in sorted(roads): print(r)

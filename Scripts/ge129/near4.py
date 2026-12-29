
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
c=(-273607,-217357,3664)
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if not ("Guard" in lab or "Leit" in lab or "Rail_" in lab and "RE6" not in lab): continue
    o,e=a.get_actor_bounds(False)
    dx=max(abs(c[0]-o.x)-e.x,0); dy=max(abs(c[1]-o.y)-e.y,0)
    d=math.hypot(dx,dy)
    if d<6000:
        sm=a.static_mesh_component.static_mesh if isinstance(a, unreal.StaticMeshActor) else None
        print(lab, round(d), [round(v) for v in (o.x,o.y,o.z)], [round(v) for v in (e.x,e.y,e.z)], a.get_actor_location(), a.get_actor_rotation(), sm.get_path_name() if sm else None, a.get_folder_path(), a.is_hidden_ed())

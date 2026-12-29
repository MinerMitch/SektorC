
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
c=(-274424,-218235,3668)
for a in eas.get_all_level_actors():
    o,e=a.get_actor_bounds(False)
    # distance from center to box
    dx=max(abs(c[0]-o.x)-e.x,0); dy=max(abs(c[1]-o.y)-e.y,0)
    d=math.hypot(dx,dy)
    if d<3000:
        cls=a.get_class().get_name()
        meshes=[x.static_mesh.get_name() if hasattr(x,'static_mesh') and x.static_mesh else x.get_class().get_name() for x in a.get_components_by_class(unreal.PrimitiveComponent)]
        print(round(d), a.get_actor_label(), cls, [round(o.x),round(o.y),round(o.z)], [round(e.x),round(e.y),round(e.z)], a.get_folder_path(), meshes[:3])

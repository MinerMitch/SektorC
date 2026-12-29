
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
c=(-274424,-218235,3668)
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if lab.startswith("GE116_B95_Lamp") or "Catenary" in lab or "Viaduct" in lab or "TrackSeg" in lab:
        for comp in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            n=comp.get_instance_count(); best=[]
            for i in range(n):
                t=comp.get_instance_transform(i, True)
                p=t.translation
                d=math.hypot(p.x-c[0], p.y-c[1])
                if d<8000: best.append((round(d), i, round(p.x), round(p.y), round(p.z), str(t.rotation.rotator())))
            print(lab, n, sorted(best)[:6])
        if not a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            p=a.get_actor_location(); d=math.hypot(p.x-c[0], p.y-c[1])
            if d<8000: print(lab, round(d), p, a.get_actor_rotation(), a.get_actor_scale3d())

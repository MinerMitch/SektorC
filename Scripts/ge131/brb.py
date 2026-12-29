import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if 'Bruecken' not in a.get_actor_label(): continue
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        b=c.static_mesh.get_bounds()
        for i in range(c.get_instance_count()):
            t=c.get_instance_transform(i, True)
            xs=[];ys=[];zs=[]
            for fx in (-1,1):
                for fy in (-1,1):
                    for fz in (-1,1):
                        wp=t.transform_location(unreal.Vector(b.origin.x+fx*b.box_extent.x, b.origin.y+fy*b.box_extent.y, b.origin.z+fz*b.box_extent.z))
                        xs.append(wp.x); ys.append(wp.y); zs.append(wp.z)
            if max(xs)>-171000 and min(xs)<-164000 and max(ys)>-99000 and min(ys)<-94000:
                print(a.get_actor_label(), i, "x", round(min(xs)), round(max(xs)), "y", round(min(ys)), round(max(ys)), "z", round(min(zs)), round(max(zs)), "yaw", round(t.rotation.rotator().yaw,1), "pitch", round(t.rotation.rotator().pitch,1), "roll", round(t.rotation.rotator().roll,1))

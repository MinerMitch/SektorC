import unreal, math
exec(open("D:/SektorC/Scripts/ge131/ismscan.py").read().split("res={}")[0])
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        if not c.static_mesh or 'Bruecke' not in c.static_mesh.get_name(): continue
        b=c.static_mesh.get_bounds()
        for i in range(c.get_instance_count()):
            t=c.get_instance_transform(i, True)
            hits=0; tot=0; zs=[]
            for fx in (-1,-0.5,0,0.5,1):
                for fy in (-1,0,1):
                    lp=unreal.Vector(b.origin.x+fx*b.box_extent.x, b.origin.y+fy*b.box_extent.y, b.origin.z)
                    wp=t.transform_location(lp)
                    tot+=1
                    rr=rib(wp.x, wp.y)
                    if any(q[1]==0 for q in rr): hits+=1
            if hits and -210000<t.translation.x<-50000:
                print(a.get_actor_label(), c.static_mesh.get_name(), i, round(t.translation.x), round(t.translation.y), round(t.translation.z), "yaw", round(t.rotation.rotator().yaw), "sc", round(t.scale3d.x,2), round(t.scale3d.y,2), "roadhits", hits, "/", tot, "ext", round(b.box_extent.x), round(b.box_extent.y), round(b.box_extent.z))

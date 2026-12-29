
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/ismscan.py").read().split("res={}")[0])
skip=("Dash","Crosswalk","Gully","Flicken","Baum","Tree","Gras","Grass","Bush","Hecke","Wildkraut","Gebuesch","Strauch","Hydrant","House","Haus")
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    if a.get_editor_property('hidden'): continue
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        mm=c.static_mesh
        if not mm or any(s in mm.get_name() or s in lb for s in skip): continue
        b=mm.get_bounds()
        items=[]
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            items=[(i,c.get_instance_transform(i, True)) for i in range(c.get_instance_count())]
        else:
            items=[(-1,c.get_world_transform())]
        for i,t in items:
            L=t.translation
            if not(-206000<L.x<-55000 and -106000<L.y<-18000): continue
            n=0; tot=0
            for fx in (-1,-0.5,0,0.5,1):
                for fy in (-1,-0.5,0,0.5,1):
                    wp=t.transform_location(unreal.Vector(b.origin.x+fx*b.box_extent.x, b.origin.y+fy*b.box_extent.y, b.origin.z))
                    tot+=1
                    if any(q[1]==0 for q in rib(wp.x,wp.y)): n+=1
            if n:
                ctr=t.transform_location(b.origin)
                print(lb, mm.get_name(), i, "ctr", round(ctr.x), round(ctr.y), round(ctr.z), "zext", round(b.box_extent.z*t.scale3d.z), "asph", n, "/", tot, "yaw", round(t.rotation.rotator().yaw))


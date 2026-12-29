
import unreal
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
centers=[("amp9",-107671,-56053),("amp36",-108249,-56477),("pfl154",-116006,-64234)]
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if not c.static_mesh: continue
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                L=c.get_instance_transform(i,True).translation
                for k,x,y in centers:
                    if (L.x-x)**2+(L.y-y)**2 < 900**2:
                        print(k, lb, i, c.static_mesh.get_name(), round(L.x), round(L.y), round(L.z), "vis", c.is_visible())
        else:
            L=c.get_world_location()
            for k,x,y in centers:
                if (L.x-x)**2+(L.y-y)**2 < 900**2:
                    print(k, "SMA", lb, c.static_mesh.get_name(), round(L.x), round(L.y), round(L.z))


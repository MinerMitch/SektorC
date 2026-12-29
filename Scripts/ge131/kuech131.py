
import unreal
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
for cx,cy in [(-116087,-64376),(-115335,-64832)]:
  for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if not c.static_mesh: continue
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                L=c.get_instance_transform(i,True).translation
                if (L.x-cx)**2+(L.y-cy)**2 < 2500**2:
                    print(lb, i, c.static_mesh.get_name(), round(L.x), round(L.y), round(L.z), "vis", c.is_visible())
        else:
            L=c.get_world_location()
            o,e=a.get_actor_bounds(False)
            if (L.x-cx)**2+(L.y-cy)**2 < 4000**2 or ((o.x-cx)**2+(o.y-cy)**2 < (max(e.x,e.y)+1500)**2):
                print("SMA", lb, c.static_mesh.get_name(), round(L.x), round(L.y), round(L.z), "b", round(o.x), round(o.y), round(o.z), round(e.x), round(e.y), round(e.z))


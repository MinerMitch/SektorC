
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/ismscan.py").read().split("res={}")[0])
line=[(-61658,-25125),(-91330,-47213),(-120776,-68711),(-144583,-84901),(-170445,-97539),(-201538,-102513)]
def dl(x,y):
    best=1e12
    for i in range(len(line)-1):
        ax,ay=line[i]; bx,by=line[i+1]
        dx,dy=bx-ax,by-ay
        t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
        best=min(best, math.hypot(x-ax-t*dx, y-ay-t*dy))
    return best
names={}
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    for c in a.get_components_by_class(unreal.MeshComponent):
        m = c.static_mesh if isinstance(c, unreal.StaticMeshComponent) else None
        mn = m.get_name() if m else c.get_class().get_name()
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                L=c.get_instance_transform(i, True).translation
                if dl(L.x,L.y)<2500: names[(lb,mn)]=names.get((lb,mn),0)+1
        else:
            L=c.get_world_location()
            if dl(L.x,L.y)<2500:
                names[(lb,mn,a.get_class().get_name(), a.get_editor_property('hidden'))]=names.get((lb,mn,a.get_class().get_name(), a.get_editor_property('hidden')),0)+1
for k,v in sorted(names.items(), key=lambda kv: kv[0][1]): print(v, k)


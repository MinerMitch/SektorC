import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
line=[(-61658,-25125),(-91330,-47213),(-120776,-68711),(-144583,-84901),(-170445,-97539),(-201538,-102513)]
def dist(x,y):
    best=1e12
    for i in range(len(line)-1):
        ax,ay=line[i]; bx,by=line[i+1]
        dx,dy=bx-ax,by-ay
        t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
        best=min(best, math.hypot(x-ax-t*dx, y-ay-t*dy))
    return best
for a in eas.get_all_level_actors():
    lb=a.get_actor_label(); cn=a.get_class().get_name()
    L=a.get_actor_location()
    d=dist(L.x,L.y)
    isveh = any(k in (lb+cn).lower() for k in ['auto','car','veh','suv','park'])
    if isveh and d<3000:
        meshes=[]
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if c.static_mesh: meshes.append(c.static_mesh.get_name() + ('x%d'%c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else ''))
        for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
            if c.skeletal_mesh_asset if hasattr(c,'skeletal_mesh_asset') else None: meshes.append('SK')
        print(round(d), lb, cn, (round(L.x),round(L.y),round(L.z)), round(a.get_actor_rotation().yaw), meshes[:3], 'hidden', a.get_editor_property('hidden'))
# parked HISM near route
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m=c.static_mesh
        mn=m.get_name() if m else ''
        if not any(k in mn.lower() for k in ['veh','car','auto']): continue
        for i in range(c.get_instance_count()):
            t=c.get_instance_transform(i, True).translation
            d=dist(t.x,t.y)
            if d<1500:
                print('ISM', round(d), a.get_actor_label(), mn, i, (round(t.x),round(t.y),round(t.z)))

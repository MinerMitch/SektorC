import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cnt={}
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.MeshComponent):
        if isinstance(c, unreal.StaticMeshComponent): continue
        cn=c.get_class().get_name()
        cnt[cn]=cnt.get(cn,0)+1
        L=c.get_world_location()
        if -172000<L.x<-163000 and -99000<L.y<-94000:
            mn = c.static_mesh.get_name() if hasattr(c,'static_mesh') and c.static_mesh else ''
            print("NONSM", a.get_actor_label(), cn, c.get_name(), mn, round(L.x), round(L.y), round(L.z))
print(cnt)
# also check ISM with benches names
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if c.static_mesh and any(s in c.static_mesh.get_name().lower() for s in ('bank','bench','sitz','concrete_block','barriere','beton')):
            print("MESH", a.get_actor_label(), c.static_mesh.get_name(), c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else 1)

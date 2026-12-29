import unreal, json
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out={}
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m=c.static_mesh
        mn=m.get_name() if m else ''
        lab=a.get_actor_label()
        if not any(k in (mn+lab).lower() for k in ['haus','gebaeude','gewerbe','bldg','building','vorort','industrie','garage','schuppen','kirche','turm']): continue
        bb=m.get_bounding_box() if m else None
        lst=[]
        for i in range(c.get_instance_count()):
            t=c.get_instance_transform(i, True)
            r=t.rotation.rotator()
            lst.append([i,t.translation.x,t.translation.y,t.translation.z,r.yaw,r.pitch,r.roll,t.scale3d.x,t.scale3d.y,t.scale3d.z])
        out[lab+"|"+c.get_name()]=dict(mesh=m.get_path_name() if m else None, bb=[[bb.min.x,bb.min.y,bb.min.z],[bb.max.x,bb.max.y,bb.max.z]] if bb else None, inst=lst, visible=c.is_visible(), hidden=a.get_editor_property('hidden'))
        print(lab, mn, len(lst), bb.min if bb else None, bb.max if bb else None, c.is_visible())
# static mesh building actors not combined
sm=[]
for a in eas.get_all_level_actors():
    if a.get_components_by_class(unreal.InstancedStaticMeshComponent): continue
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m=c.static_mesh
        if not m: continue
        mn=m.get_name()
        if any(k in (mn+a.get_actor_label()).lower() for k in ['haus','bldg','building','gewerbe','vorort']):
            o,e=a.get_actor_bounds(False)
            sm.append([a.get_actor_label(), mn, o.x,o.y,o.z,e.x,e.y,e.z, c.is_visible()])
out['_SMA']=sm
print('SMA building-like', len(sm))
json.dump(out, open('D:/SektorC/Scripts/ge131b/bldinst.json','w'))


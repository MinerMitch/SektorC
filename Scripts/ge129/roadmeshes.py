
import unreal, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
res=[]
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m = c.static_mesh
        if not m: continue
        mats = [c.get_material(i).get_name() if c.get_material(i) else None for i in range(c.get_num_materials())]
        if any(mt and "sphalt" in mt for mt in mats) or "Road" in m.get_name() or "Str" in m.get_name() or "B95" in m.get_name() or "A72" in m.get_name():
            o,e = a.get_actor_bounds(False)
            n = c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else 1
            res.append(dict(lab=a.get_actor_label(), mesh=m.get_name(), mats=mats, c=(round(o.x),round(o.y),round(o.z)), e=(round(e.x),round(e.y),round(e.z)), n=n, comp=c.get_name()))
print(len(res))
open("D:/SektorC/Scripts/ge129/roadmeshes.json","w").write(json.dumps(res))
for r in res:
    if r['e'][0] > 3000 or r['e'][1] > 3000 or 'A72' in r['mesh'] or 'B95' in r['mesh'] or 'Leipz' in r['mesh']:
        print(r['lab'], r['mesh'], r['mats'][:3], r['c'], r['e'], r['n'])


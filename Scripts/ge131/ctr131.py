
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/ismscan.py").read().split("res={}")[0])
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
def stack(x,y):
    out=[]; z0=20000.0
    for k in range(8):
        h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if h is None: break
        t=h.to_tuple()
        if not t[0]: break
        a=t[9]; c=t[10]
        out.append((a.get_actor_label() if a else "?", c.get_name() if c else "?", round(t[4].z), t[11] if len(t)>11 else None))
        z0=t[4].z-0.5
    return out
pts={"schrank29":None}
# find white cabinet: search components near pr_29? Instead scan all non-instanced comps and ISM whose bounds center is on asphalt
res=[]
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    if lb.startswith(("SM_Gelaende","SM_Strassen","SM_Gebaeude","CRO_","GE118")) or a.get_editor_property('hidden'): continue
    for c in a.get_components_by_class(unreal.MeshComponent):
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            m=c.static_mesh
            if not m: continue
            b=m.get_bounds()
            for i in range(c.get_instance_count()):
                t=c.get_instance_transform(i, True)
                ctr=t.transform_location(b.origin)
                rr=rib(ctr.x, ctr.y)
                if any(q[1]==0 for q in rr) and max(b.box_extent.x,b.box_extent.y)*max(t.scale3d.x,t.scale3d.y) > 40 and 'Dash' not in m.get_name() and 'Crosswalk' not in m.get_name() and 'Gully' not in m.get_name() and 'Flicken' not in m.get_name():
                    res.append(("ISM", lb, m.get_name(), i, round(ctr.x), round(ctr.y), round(ctr.z), round(t.translation.z), round(b.box_extent.x*t.scale3d.x), round(b.box_extent.y*t.scale3d.y), round(b.box_extent.z*t.scale3d.z)))
        else:
            try: o,e,r=unreal.SystemLibrary.get_component_bounds(c)
            except Exception: continue
            rr=rib(o.x,o.y)
            if any(q[1]==0 for q in rr) and e.z<800 and e.z>15 and max(e.x,e.y)<3000:
                mn = c.static_mesh.get_name() if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh else c.get_class().get_name()
                res.append(("SM", lb, mn, -1, round(o.x), round(o.y), round(o.z), round(c.get_world_location().z), round(e.x), round(e.y), round(e.z)))
for r in res: print(r)


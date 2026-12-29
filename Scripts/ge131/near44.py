import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
def near(x,y,R):
    for a in eas.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m=c.static_mesh
            if not m: continue
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                for i in range(c.get_instance_count()):
                    L=c.get_instance_transform(i, True).translation
                    if math.hypot(L.x-x,L.y-y)<R: print("ISM", a.get_actor_label(), m.get_name(), i, round(L.x), round(L.y), round(L.z), round(c.get_instance_transform(i, True).rotation.rotator().yaw))
            else:
                o,e,rr=unreal.SystemLibrary.get_component_bounds(c)
                if math.hypot(o.x-x,o.y-y)<R+max(e.x,e.y) and e.z<1500:
                    print("SM", a.get_actor_label(), a.get_class().get_name(), m.get_name(), round(o.x), round(o.y), round(o.z), "ext", round(e.x), round(e.y), round(e.z))
print("== 44")
near(-168228,-96320,3000)
print("== 47")
near(-176420,-97928,2500)
for (x,y) in [(-176420,-97928),(-176420,-97928)]:
    pass
h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(-176420,-97928,20000), unreal.Vector(-176420,-97928,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
t=h.to_tuple(); print("ground47", t[0], t[4], t[9].get_actor_label() if t[9] else None)

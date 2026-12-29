
import unreal, json, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
bk=json.load(open("D:/SektorC/Backups/GE129/moved_buildings_orig.json"))
ign=[a for l,a in acts.items() if "TrafficVeh" in l or "TrafficLane" in a.get_class().get_name()]
for b in bk:
    comp=acts[b["actor"]].get_component_by_class(unreal.InstancedStaticMeshComponent)
    tr=comp.get_instance_transform(b["idx"], True)
    l=tr.translation
    sm=comp.static_mesh
    bb=sm.get_bounds()
    hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(l.x,l.y,l.z+5000), unreal.Vector(l.x,l.y,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
    s=[]
    for h in hits or []:
        t=h.to_tuple(); a=t[9].get_actor_label() if t[9] else ""
        if "Gebaeude" in a: continue
        m=t[10].get_material(0)
        s.append((round(t[5].z), a[:26], m.get_name()[:20] if m else ""))
    print(b["actor"].replace("HISM_ChemnitzWest_Gebaeude_",""), b["idx"], [round(l.x),round(l.y),round(l.z)], "oldz", round(b["loc"][2]), "meshz", round(bb.origin.z-bb.box_extent.z), s[:3])

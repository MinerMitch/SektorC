
import unreal, json, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
moves=json.load(open("D:/SektorC/Scripts/ge129/moves.json"))
ign=[a for l,a in acts.items() if "TrafficVeh" in l or "TrafficLane" in a.get_class().get_name()]
backup=[]
def ground(x,y,ztop):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,ztop), unreal.Vector(x,y,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
    for h in hits or []:
        t=h.to_tuple()
        a=t[9].get_actor_label() if t[9] else ""
        if "Gebaeude" in a or "gebaeude" in a: continue
        return t[5].z, a
    return None, None
for mv in moves:
    a=acts[mv["actor"]]
    comp=a.get_component_by_class(unreal.InstancedStaticMeshComponent)
    tr=comp.get_instance_transform(mv["idx"], True)
    l=tr.translation
    backup.append(dict(actor=mv["actor"], idx=mv["idx"], loc=[l.x,l.y,l.z]))
    nx=l.x+mv["dir"][0]*mv["shift"]; ny=l.y+mv["dir"][1]*mv["shift"]
    gz,ga=ground(nx,ny,l.z+3000)
    nz=l.z if gz is None else gz
    nt=unreal.Transform(location=unreal.Vector(nx,ny,nz), rotation=tr.rotation.rotator(), scale=tr.scale3d)
    comp.update_instance_transform(mv["idx"], nt, True, True, True)
    print(mv["actor"], mv["idx"], "moved", round(mv["shift"]), "to", round(nx), round(ny), round(nz), "ground", ga, "oldz", round(l.z))
json.dump(backup, open("D:/SektorC/Backups/GE129/moved_buildings_orig.json","w"))
# Infotafel instance 39
c=acts["HISM_NWO_Infotafel"]
comp=c.get_component_by_class(unreal.InstancedStaticMeshComponent)
tr=comp.get_instance_transform(39, True); l=tr.translation
print("infotafel", l, comp.get_instance_count())

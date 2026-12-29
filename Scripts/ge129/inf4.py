
import unreal, json, os
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
a={a.get_actor_label():a for a in eas.get_all_level_actors()}["HISM_NWO_Infotafel"]
c=a.get_components_by_class(unreal.InstancedStaticMeshComponent)[0]
t=c.get_instance_transform(39, True)
bp="D:/SektorC/Backups/GE129/infotafel39_orig.json"
if not os.path.exists(bp):
    q=t.rotation
    json.dump({"loc":[t.translation.x,t.translation.y,t.translation.z],"quat":[q.x,q.y,q.z,q.w]}, open(bp,"w"))
rx,ry=0.638916,-0.769277
nx=t.translation.x + rx*-1150; ny=t.translation.y + ry*-1150
h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(nx,ny,t.translation.z+600), unreal.Vector(nx,ny,t.translation.z-400), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
tt=h.to_tuple()
print(tt[5], tt[9].get_actor_label())
nt=unreal.Transform(location=unreal.Vector(nx,ny,tt[5].z), rotation=t.rotation.rotator(), scale=t.scale3d)
c.update_instance_transform(39, nt, True, True, True)
print(c.get_instance_transform(39, True))
a.modify()

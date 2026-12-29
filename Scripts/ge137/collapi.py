import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
sms = unreal.StaticMeshEditorSubsystem
P([m for m in dir(sms) if "coll" in m.lower() or "lod" in m.lower()])
P([m for m in dir(unreal) if "CollisionShape" in m or "ScriptCollision" in m])
# count SMA shrubs
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
c04=c06=0
h04=h06=0
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.StaticMeshActor):
        sm = a.static_mesh_component.static_mesh
        if sm:
            n = sm.get_name()
            if n == "SM_GE135_Strauch_Alder_Sapling_04": c04 += 1
            if n == "SM_GE135_Strauch_Alder_Sapling_06": c06 += 1
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        sm = c.get_editor_property("static_mesh")
        if not sm: continue
        n = sm.get_name()
        if n == "SM_GE135_Strauch_Alder_Sapling_04": h04 += c.get_instance_count()
        if n == "SM_GE135_Strauch_Alder_Sapling_06": h06 += c.get_instance_count()
P("SMA04", c04, "SMA06", c06, "HISM04", h04, "HISM06", h06)
open(r"D:\SektorC\Scripts\ge137\collapi.txt","w",encoding="utf-8").write("\n".join(OUT))

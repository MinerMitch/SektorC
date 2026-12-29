import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = ues.get_editor_world()
print("world", w.get_name(), "pie", les.is_in_play_in_editor())
allA=eas.get_all_level_actors()
print("actors", len(allA))
keys=["GE118_Leipziger","CRO_NWO_Roads","CRO_ChemnitzWest","SM_Strassen","SM_Gelaende","Flicken","Dashes","Crosswalk","GE130"]
for a in sorted(allA, key=lambda a:a.get_actor_label()):
    lb=a.get_actor_label()
    if any(k.lower() in lb.lower() for k in keys) or "gras" in lb.lower():
        info=[]
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m=c.static_mesh
            mats=[c.get_material(i).get_name() if c.get_material(i) else None for i in range(c.get_num_materials())]
            info.append((c.get_name(), m.get_path_name() if m else None, c.is_visible(), mats[:6]))
        t=a.get_actor_transform()
        print(lb, a.get_class().get_name(), "hiddenEd", a.is_hidden_ed(), "loc", [round(v) for v in (t.translation.x,t.translation.y,t.translation.z)], "scale", [round(v,3) for v in (t.scale3d.x,t.scale3d.y,t.scale3d.z)], info)
print("cam", ues.get_level_viewport_camera_info())


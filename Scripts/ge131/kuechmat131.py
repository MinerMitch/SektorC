import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    if lb.startswith("GE117_Ampel_kuechwald"):
        r=a.get_actor_rotation()
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            print(lb, c.static_mesh.get_path_name(), "rot", round(r.pitch,1), round(r.yaw,1), round(r.roll,1), "scale", a.get_actor_scale3d(), [ (c.get_material(k).get_name() if c.get_material(k) else None) for k in range(c.get_num_materials())], "col", c.get_collision_enabled())
        for ch in a.get_components_by_class(unreal.ChildActorComponent): print(" child", ch)
